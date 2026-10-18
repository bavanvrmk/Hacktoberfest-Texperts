"""Isolated presentation and API contract checks; no desktop actions or model calls."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from core import config_manager, workflow_manager
from src.architecture import database_logger, roi_dashboard
from ui.theme import THEMES


class WorkspaceUIContracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        database = str(Path(self.temp.name) / 'test.db')
        for module in (database_logger, workflow_manager, roi_dashboard):
            patcher = patch.object(module, 'DB_PATH', database)
            patcher.start()
            self.addCleanup(patcher.stop)
        for attribute, value in [('CONFIG_DIR', self.temp.name), ('CONFIG_FILE', str(Path(self.temp.name) / 'settings.json'))]:
            patcher = patch.object(config_manager, attribute, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        database_logger.init_db()
        self.client = TestClient(roi_dashboard.app)
        self.addCleanup(self.client.close)

    def test_all_pages_render_with_shared_navigation_and_dialog(self):
        for route in ('/', '/workflows', '/settings'):
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertIn('aria-current="page"', response.text)
                self.assertIn('id="command-dialog"', response.text)
                self.assertIn('prefers-reduced-motion', response.text)
                self.assertNotIn('fonts.googleapis.com', response.text)

    def test_zero_temperature_survives_rendering(self):
        self.client.post('/api/settings', json={'temperature': 0.0})
        html = self.client.get('/settings').text
        self.assertIn('value="0.0"', html)
        self.assertEqual(self.client.get('/api/settings').json()['temperature'], 0)

    def test_workflow_edit_preserves_uncommon_action_contract(self):
        response = self.client.post('/api/workflows', json={
            'name': 'UI contract', 'command': 'Do not execute',
            'steps': [{'action': 'custom_action', 'target': 'text <tag> "quoted"', 'description': 'Keep description'}],
        })
        self.assertEqual(response.status_code, 200)
        workflow_id = response.json()['id']
        workflow = self.client.get(f'/api/workflows/{workflow_id}').json()
        self.assertEqual(workflow['steps'][0]['action'], 'custom_action')
        saved = self.client.put(f'/api/workflows/{workflow_id}', json={'name': 'Edited', 'steps': workflow['steps']})
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()['workflow']['steps'][0]['description'], 'Keep description')
        self.assertEqual(self.client.delete(f'/api/workflows/{workflow_id}').status_code, 200)
        self.assertEqual(self.client.get(f'/api/workflows/{workflow_id}').status_code, 404)

    def test_log_notes_and_start_time_contract(self):
        task_id, started = database_logger.log_task_start('A <tag> task')
        database_logger.log_task_end(task_id, started, cloud_cost_saved_usd=0.01, notes='Actual trace')
        row = self.client.get('/api/stats').json()['logs'][0]
        self.assertEqual(row[7], 'Actual trace')
        log = self.client.get(f'/api/logs/{task_id}').json()
        self.assertIn('start_time', log)
        self.assertEqual(log['notes'], 'Actual trace')

    def test_theme_keys_remain_compatible(self):
        self.assertEqual(set(THEMES), {'neo_brutalist', 'retro_ivory', 'dark_brutalist'})
        required = set(THEMES['neo_brutalist'])
        for theme in THEMES.values():
            self.assertEqual(set(theme), required)


if __name__ == '__main__':
    unittest.main()
