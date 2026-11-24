from urllib.parse import urlparse   # splits a link into parts, e.g. the website name

from django.db import models

class Signature(models.Model):
    """ Someone who signed the manifesto """
    name = models.CharField(max_length=100)
    organisation = models.CharField(max_length=100, blank=True)
    email = models.EmailField(unique=True, error_messages={'unique': "This email has already signed the manifesto."})
    signed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """ How a signature is shown, e.g. in the admin site """
        return self.name


class Subscriber(models.Model):
    """ Someone who wants the newsletter """
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class Newsletter(models.Model):
    """ One issue of the monthly newsletter: what is going on in Hybrid Intelligence this month.
        Written in the admin site. sent_at stays empty until the issue has been sent to everyone. """
    subject = models.CharField(max_length=200)
    text = models.TextField()                                   # TextField = text of any length, with line breaks
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)       # empty = not sent yet (a draft)

    class Meta:
        ordering = ['-created_at']                              # newest first ("-" means newest to oldest)

    def __str__(self):
        return self.subject


class FaqCategory(models.Model):
    """ A group of FAQ questions, e.g. 'HI and Human Expertise'. Shown as a heading on the FAQ page. """
    title = models.CharField(max_length=200)
    anchor = models.SlugField(unique=True)          # the page address part for jumping to it, e.g. #hi-and-human-expertise
    order = models.PositiveIntegerField(default=0)  # the place on the page: 1 first, 2 second, ...

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'FAQ categories'

    def __str__(self):
        return self.title


class FaqQuestion(models.Model):
    """ One question and its answer. Each question belongs to one category: that's the ForeignKey
        (like Player -> Team in the slides). related_name='questions' lets a category find its
        questions with category.questions.all(). """
    category = models.ForeignKey(FaqCategory, on_delete=models.CASCADE, related_name='questions')
    number = models.PositiveIntegerField()          # the number shown in front of the question (1-80)
    question = models.CharField(max_length=300)
    answer = models.TextField()                     # empty lines separate the paragraphs

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"{self.number}. {self.question}"


class PressArticle(models.Model):
    """ One story about Hybrid Intelligence in the news (the Press page). The link goes to the
        article on the newspaper's own website. Added and edited in the admin site. """
    title = models.CharField(max_length=300)
    outlet = models.CharField(max_length=200, blank=True)       # the newspaper or site, e.g. "DR"
    date = models.DateField()
    excerpt = models.TextField(blank=True)                      # the short summary on the card
    url = models.URLField(max_length=500)                       # the link to the article
    image = models.ImageField(upload_to='press/', blank=True)   # saved in media/press/ (needs Pillow)

    class Meta:
        ordering = ['-date']                                    # newest first

    def __str__(self):
        return self.title


class Publication(models.Model):
    """ One research publication on the Research page. "Read more" links to the full text. """
    title = models.CharField(max_length=300)
    date = models.CharField(max_length=50)          # as written, e.g. "1 May 2026" or "October 2026" (not always a full date)
    excerpt = models.TextField(blank=True)
    authors = models.TextField(blank=True)          # the names, separated by commas
    url = models.URLField(max_length=500)
    order = models.PositiveIntegerField(default=0)  # the place on the page: 1 = first (shown as "Latest")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

    def author_names(self):
        """ The authors as a list of names (the text is split at the commas) """
        return [name.strip() for name in self.authors.split(',') if name.strip()]

    def first_authors(self):
        """ The first 8 names, for the page; the rest are behind "+ N more" """
        return self.author_names()[:8]

    def other_authors(self):
        return self.author_names()[8:]


class ResearchSubmission(models.Model):
    """ Research that a visitor shares with us through the "Share your research" form. """
    name = models.CharField(max_length=100)
    email = models.EmailField()
    title = models.CharField(max_length=300)                 # the publication's title
    link = models.URLField(max_length=500, blank=True)       # where it can be read (optional)
    description = models.TextField()                         # a short description of the work
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.title} ({self.name})"


class UseCase(models.Model):
    """ One example of Hybrid Intelligence in practice (the Use Cases page). The link goes to the full story. """
    KINDS = [                                       # the four types: (stored in the database, shown on the page)
        ('partner', 'Partner Use Case'),
        ('iconic', 'Iconic Use Case'),
        ('contributed', 'Contributed Use Case'),
        ('educational', 'Educational Use Case'),
    ]
    organisation = models.CharField(max_length=200)
    title = models.CharField(max_length=300)
    kind = models.CharField(max_length=20, choices=KINDS)   # choices = only these four are allowed (a menu in the admin site)
    url = models.URLField(max_length=500)
    image = models.ImageField(upload_to='use_cases/', blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.organisation}: {self.title}"


class UseCaseSubmission(models.Model):
    """ A use case that a visitor shares with us through the "Share your use case" form. """
    name = models.CharField(max_length=100)
    email = models.EmailField()
    organisation = models.CharField(max_length=200)
    title = models.CharField(max_length=300)                 # a short title for the use case
    link = models.URLField(max_length=500, blank=True)       # where to read more (optional)
    description = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.title} ({self.organisation})"


class EnvironmentalTool(models.Model):
    """ One tool in the GenAI Environmental Toolbox (Tools & Frameworks → Environmental toolbox):
        something that measures the energy use or CO₂ of AI. The page can filter them by kind and by who it's for. """
    KINDS = [                                        # the four kinds of tool: (stored in the database, shown on the page)
        ('code', 'Code libraries and trackers'),
        ('board', 'Leaderboards'),
        ('calc', 'Web calculators'),
        ('method', 'Methods, frameworks and algorithms'),
    ]
    PHASES = [('training', 'Training'), ('inference', 'Inference'), ('both', 'Training and inference')]
    PUBLICATIONS = [('peer', 'Peer-reviewed'), ('workshop', 'Workshop paper'), ('preprint', 'Preprint or report')]
    AUDIENCES = [('res', 'Researchers'), ('gen', 'Practitioners & organizations'), ('dev', 'Developers & IT')]

    name = models.CharField(max_length=200)
    kind = models.CharField(max_length=10, choices=KINDS)
    year = models.CharField(max_length=20, blank=True)            # text, because some have none
    made_by = models.CharField(max_length=300, blank=True)
    for_whom = models.CharField(max_length=300, blank=True)       # e.g. "Developers, researchers"
    audiences = models.CharField(max_length=50, blank=True)       # for the filter: codes from AUDIENCES with spaces, e.g. "dev res"
    measures = models.CharField(max_length=300, blank=True)       # e.g. "Power consumption, CO₂ estimate"
    phase = models.CharField(max_length=10, choices=PHASES)
    description = models.TextField()
    strength = models.TextField(blank=True)
    weakness = models.TextField(blank=True)
    note = models.TextField(blank=True)
    url = models.URLField(max_length=500)
    publication = models.CharField(max_length=10, choices=PUBLICATIONS, blank=True)   # blank = no publication
    publication_venue = models.CharField(max_length=200, blank=True)                 # e.g. "NeurIPS 2025"
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name

    def link_label(self):
        """ The text on the tool's button, which depends on its kind """
        return {'code': 'Open tool', 'board': 'Open leaderboard', 'calc': 'Open calculator'}.get(self.kind, 'Read the paper')

    def website(self):
        """ Just the website's name from the link, e.g. "codecarbon.io" (shown under the button) """
        return urlparse(self.url).netloc.removeprefix('www.')


class ToolboxDocument(models.Model):
    """ A guideline or policy document, or a piece of further reading, on the Environmental toolbox page. """
    KINDS = [('guideline', 'Guidelines and policy'), ('reading', 'Further reading')]
    PUBLISHERS = [('gov', 'Government'), ('ind', 'Independent')]

    title = models.CharField(max_length=400)
    kind = models.CharField(max_length=10, choices=KINDS)
    year = models.CharField(max_length=20, blank=True)
    made_by = models.CharField(max_length=300, blank=True)
    publisher = models.CharField(max_length=5, choices=PUBLISHERS, blank=True)   # guidelines only
    document_type = models.CharField(max_length=100, blank=True)                 # e.g. "Legal framework", "Survey"
    for_whom = models.CharField(max_length=300, blank=True)
    description = models.TextField()
    note = models.CharField(max_length=200, blank=True)                          # e.g. "Not open access."
    url = models.URLField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

    def website(self):
        return urlparse(self.url).netloc.removeprefix('www.')
