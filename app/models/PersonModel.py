from Infrastructure.Setups.ConnectionSetup import context

class PersonModel(context.Model):
    __tablename__ = 'users'

    id = context.Column(context.Integer, primary_key=True, autoincrement=True)
    name = context.Column(context.String(255), nullable=False)
    cpf = context.Column(context.String(14), unique=True, nullable=False)
    birth_date = context.Column(context.Date, nullable=False)
    phone = context.Column(context.String(20))
    email = context.Column(context.String(255), unique=True, nullable=False)
    privacy_policy = context.Column(context.Boolean, nullable=False, default=False)
    afya_research = context.Column(context.Boolean, nullable=False, default=False)
    crm = context.Column(context.String(50), nullable=True)
    is_doctor = context.Column(context.Boolean, nullable=False, default=False)
    updated_date = context.Column(context.TIMESTAMP, server_default=context.func.current_timestamp(), onupdate=context.func.current_timestamp())

    # Relacionamento 1:N com Surveys
    surveys = context.relationship("SurveyModel", back_populates="user")