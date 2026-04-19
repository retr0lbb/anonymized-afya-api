# Serviço para lidar com dados genéricos
# Originalmente em services/Services/DataService.py

class DataService:
    def __init__(self):
        self.data = []

    def add_data(self, item):
        self.data.append(item)

    def list_data(self):
        return self.data