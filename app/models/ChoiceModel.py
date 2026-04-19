from Infrastructure.Setups.ConnectionSetup import context

class ChoiceModel(context.Model):
    __tablename__ = 'choices'

    id = context.Column(context.Integer, primary_key=True, autoincrement=True)
    description = context.Column(context.String(50), nullable=False)