from flask_mongoengine import MongoEngine
from flask_bcrypt import Bcrypt

# Initialize extensions here (without app)
db = MongoEngine()
bcrypt = Bcrypt()
