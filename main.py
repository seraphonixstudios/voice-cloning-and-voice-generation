import sys
import os
import json
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt, QSettings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('voxforge.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('VoxForge')


def load_config():
    config_path = Path(__file__).parent / 'config.json'
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'theme': 'dark',
        'default_voice': 'en-US-AriaNeural',
        'output_format': 'wav',
        'sample_rate': 48000,
        'recent_projects': [],
        'cloned_voices': {},
        'presets': {}
    }


def setup_application():
    app = QApplication(sys.argv)
    app.setApplicationName('VoxForge Pro')
    app.setOrganizationName('VoxForge')
    app.setOrganizationDomain('voxforge.ai')
    
    from voxforge.ui.main_window import MainWindow
    from voxforge.utils.stylesheet import get_current_stylesheet
    
    config = load_config()
    theme = config.get('theme', 'cyberpunk')
    app.setStyleSheet(get_current_stylesheet(theme))
    
    window = MainWindow()
    window.show()
    
    return app, window


def main():
    try:
        logger.info('Starting VoxForge Pro...')
        config = load_config()
        app, window = setup_application()
        
        logger.info('Application initialized successfully')
        sys.exit(app.exec())
        
    except Exception as e:
        logger.exception(f'Fatal error: {e}')
        QMessageBox.critical(None, 'Error', f'Failed to start application: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()
