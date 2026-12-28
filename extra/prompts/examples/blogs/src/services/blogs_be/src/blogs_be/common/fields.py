from django.db import models
from django.utils.timezone import now


class AutoCreatedAtField(models.DateTimeField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("editable", False)
        kwargs.setdefault("default", now)
        super().__init__(*args, **kwargs)


class SingleLineTextField(models.TextField):
    def formfield(self, **kwargs):
        from django.forms import TextInput

        kwargs["widget"] = TextInput(attrs={"size": "40"})
        return super().formfield(**kwargs)
