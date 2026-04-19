from Infrastructure.Setups.ConnectionSetup import context

class MomentModel(context.Model):
    __tablename__ = 'moments'

    id = context.Column(context.Integer, primary_key=True, autoincrement=True)
    description = context.Column(context.String(50), nullable=False)