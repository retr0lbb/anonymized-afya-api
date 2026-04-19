from flask import Flask
from flask_cors import CORS
from Infrastructure.Setups.ConnectionSetup import context, url_context
from Application.Controllers.PersonController import PersonController
from Application.Controllers.SurveyController import SurveyController
from Application.Controllers.ChoicesController import ChoicesController
from Application.Controllers.MomentsController import MomentsController
from Application.Controllers.FacultyInterestController import FacultyInterestController
from Application.Controllers.DataController import DataController



app = Flask(__name__)



allowed_origins = [
    'http://localhost:3000',
    'http://localhost:3001',
    'http://localhost:3002',
    'http://localhost:3003',
    'http://localhost:3004',
    'http://localhost:3005',
    'http://localhost:3006',
    'https://afya.picbrand.dev.br',
    'https://afya-dashboard.picbrand.dev.br'
]


CORS(
    app,
    origins=allowed_origins,
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.config['SQLALCHEMY_DATABASE_URI'] = url_context
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

context.init_app(app)

PersonController.setup_controller(app)
SurveyController.setup_controller(app)
ChoicesController.setup_controller(app)
MomentsController.setup_controller(app)
FacultyInterestController.setup_controller(app)
DataController.setup_controller(app)


with app.app_context():
    context.create_all()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3334, debug=True)