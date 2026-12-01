import datetime
from django.db import models

class Group(models.Model):
    title = models.CharField(max_length=16)

    class Meta:
        db_table = 'group'

    def __str__(self):
        return self.title

class Rank(models.Model):

    class Meta:
        db_table = 'rank'

    title = models.CharField(max_length=64)

    def __str__(self):
        return self.title

class Subject(models.Model):

    class Meta:
        db_table = 'subject'

    title = models.CharField(max_length=128)
    hours = models.IntegerField()
    term = models.IntegerField(null=True)
    groups = models.ManyToManyField(Group)

    def __str__(self):
        return self.title

class Lesson(models.Model):

    class Meta:
        db_table = 'lesson'

    theme = models.CharField(max_length=128)
    hours = models.IntegerField(default=0)
    number = models.IntegerField(default=0)
    date = models.DateField(default=datetime.date.today())
    TYPE_OF_ACT_CHOICES = {
        'lect': 'Лекція',
        'group': 'ГЗ',
        'pract': 'ПЗ',
        'lab': 'ЛЗ',
        'sem': 'Семінар',
        'test': 'Залік',
    }
    type_of_act = models.CharField(
        max_length=7,
        choices=TYPE_OF_ACT_CHOICES,
        default='lect',
    )
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.theme

class Cadet(models.Model):

    class Meta:
        db_table = 'cadet'

    lastname = models.CharField(max_length=128)
    firstname = models.CharField(max_length=128)
    birthdate = models.DateField(default=datetime.date.today())
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True)
    rank = models.ForeignKey(Rank, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.rank.title + " " + self.lastname + " " + self.firstname

class Mark(models.Model):

    class Meta:
        db_table = 'mark'

    value = models.IntegerField()
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True)
    cadet = models.ForeignKey(Cadet, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{ self.value }"
