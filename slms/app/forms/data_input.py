from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, IntegerField, SelectField
from wtforms.validators import DataRequired, Length, NumberRange

class DataInputForm(FlaskForm):
    """Form for user data input"""
    title = StringField('Title', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description', validators=[Length(max=500)])
    data_type = SelectField('Data Type', 
                          choices=[
                              ('text', 'Text'),
                              ('number', 'Number'),
                              ('date', 'Date'),
                              ('boolean', 'Yes/No')
                          ],
                          validators=[DataRequired()])
    value = StringField('Value', validators=[DataRequired()])
    submit = SubmitField('Generate Report')
