import os

DATABASE_URL = os.getenv('DATABASE_URL','postgresql://fishing:fishing_dev_password@localhost:5432/fishing')
REDIS_URL = os.getenv('REDIS_URL','redis://localhost:6379/0')
APP_ENV = os.getenv('APP_ENV','development')
