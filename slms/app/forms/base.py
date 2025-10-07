from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField,
    DateField, FileField, IntegerField, DecimalField, HiddenField, SelectMultipleField,
    widgets, Field
)
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional, NumberRange
from flask_wtf.file import FileAllowed, FileRequired
from app.models.user import User
from app import db

class BaseForm(FlaskForm):
    """Base form class with common functionality"""
    
    class Meta:
        # Disable CSRF for API endpoints
        csrf = False
    
    def validate_on_submit(self, extra_validators=None):
        """
        Override to add form-level validation
        """
        if not super().validate_on_submit(extra_validators):
            return False
        
        # Add any form-level validation here
        return True


class MultiCheckboxField(SelectMultipleField):
    """
    A multiple-select, except displays a list of checkboxes.
    """
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()
    
    def process_formdata(self, valuelist):
        if valuelist:
            self.data = [str(x) for x in valuelist]
        else:
            self.data = []


class SelectFieldWithPlaceholder(SelectField):
    """
    A SelectField that allows for a placeholder option with a blank value.
    """
    def __init__(self, label=None, validators=None, placeholder=None, **kwargs):
        super(SelectFieldWithPlaceholder, self).__init__(label, validators, **kwargs)
        self.placeholder = placeholder
        if placeholder is not None:
            self.choices = [('', placeholder)] + self.choices

    def __iter__(self):
        if self.placeholder:
            yield ("", self.placeholder, True)
        for value, label in self.choices:
            yield (value, label, False)

    def pre_validate(self, form):
        if self.placeholder is not None and self.data == '':
            self.data = None
        super().pre_validate(form)


class DateRangeField(Field):
    """
    A field that represents a date range with start and end dates.
    """
    start_date = DateField('Start Date', validators=[DataRequired()])
    end_date = DateField('End Date', validators=[DataRequired()])
    
    def validate_end_date(self, field):
        if self.start_date.data and field.data and field.data < self.start_date.data:
            raise ValidationError('End date must be after start date')


class SearchForm(FlaskForm):
    """
    A base search form with common search fields.
    """
    query = StringField('Search', validators=[Optional()], render_kw={"placeholder": "Search..."})
    submit = SubmitField('Search')


class PaginatedForm(FlaskForm):
    """
    A form that includes pagination controls.
    """
    page = IntegerField('Page', default=1, validators=[NumberRange(min=1)])
    per_page = IntegerField('Per Page', default=10, validators=[NumberRange(min=1, max=100)])
    
    def __init__(self, *args, **kwargs):
        super(PaginatedForm, self).__init__(*args, **kwargs)
        if not self.page.data:
            self.page.data = 1
        if not self.per_page.data:
            self.per_page.data = 10
