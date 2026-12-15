from flask import Flask
from production.setting.basic_db_process import ConfigProcess

from modules.services import Services


class BasicHandler:
    def __init__(self, app: Flask, services: Services) -> None:
        self.app = app
        self.services = services
        self._basicP: ConfigProcess = ConfigProcess(self.services.db)
