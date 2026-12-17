import datetime
from django.db import models, connection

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

    def getJournal(self, group_id):
        cadets = Cadet.objects.prefetch_related('rank').filter(group_id=group_id).order_by('lastname', 'firstname')
        lessons = Lesson.objects.filter(subject_id=self.id)
        marks = Mark.objects.filter(lesson_id__in=lessons, cadet_id__in=cadets)
        rows = []
        less = []
        for cadet in cadets:
            less_marks = []
            for lesson in lessons:
                marx = []
                for mark in marks:
                    if mark.cadet_id == cadet.id and mark.lesson_id == lesson.id:
                        marx.append( str(mark.value) )
                if len(rows) == 0:
                    less.append({
                        'date':  lesson.date.strftime("%d.%m.%y"),
                        'theme': lesson.theme,
                        'type':  lesson.get_type_of_act_display(),
                        'value': ', '.join(marx)
                    })
                less_marks.append( ', '.join(marx) )
            row = {
                'cadet': cadet.rank.title + ' ' + cadet.lastname + ' ' + cadet.firstname,
                'lessons': less_marks
            }
            rows.append(row)
        res = { 'lessons': less, 'marks': rows }
        return res

    def dictfetchall(self, cursor):
        columns = [col[0] for col in cursor.description or []]
        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    def getJournalSql(self, group_id):
        with connection.cursor() as cursor:
            cursor.execute("""
            SELECT l.id, l.date, l.theme, l.type_of_act, l.number, m.value AS mark, g.title AS "group",
                CONCAT_WS(' ', r.title, c.lastname, c.firstname ) AS name, 
                ROW_NUMBER() OVER (PARTITION BY l.id ORDER BY l.number) = 1 AS is_first
                FROM lesson l 
                LEFT JOIN subject s ON l.subject_id = s.id 
                LEFT JOIN mark m ON m.lesson_id = l.id OR m.lesson_id IS NULL 
                LEFT JOIN cadet c ON m.cadet_id = c.id OR m.cadet_id IS NULL 
                LEFT JOIN "group" g ON c.group_id = g.id 
                LEFT JOIN rank r ON c.rank_id = r.id
                WHERE s.id='%s' AND g.id='%s' OR m.lesson_id IS NULL
                ORDER BY c.lastname, c.firstname, l.number, l.date;
            """, [self.id, group_id])
            res = self.dictfetchall(cursor)
        return res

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
