from django.db import models
import uuid
from users.models import Profile # for the models to be able to comunicate with each other
# Create your models here.

class Project(models.Model):
    owner = models.ForeignKey(Profile,null=True,blank=True,on_delete=models.SET_NULL) #FK OneToOneField <-
    title = models.CharField(max_length=200)
    description = models.TextField(null=True,blank=True)
    featured_image = models.ImageField(null=True,blank=True,default="default.jpg")
    # python -m pip install pillow , run the migrations after
    
    demo_link = models.CharField(max_length=2000,null=True,blank=True)
    source_link = models.CharField(max_length=2000,null=True,blank=True)

    tags = models.ManyToManyField('Tag',blank=True) # ManyToManyField-> , '' because Tag model is under Project model

    vote_total = models.IntegerField(default=0,null=True,blank=True)
    vote_ratio = models.IntegerField(default=0,null=True,blank=True)
    created = models.DateTimeField(auto_now_add=True)
    id = models.UUIDField(default=uuid.uuid4,unique=True,
                          primary_key=True,editable=False)
    # default=uuid.uuid4 encoding type
    # editable=False no one can edit this in a form

    def __str__(self):
        return self.title
    
    class Meta:
        #ordering = ['-created']
        ordering = ['-vote_ratio','-vote_total','title'] # sorted first by top rated projects, then by also the pr. that have the more votes will take over, If all thouse don't come in to play we order by title

    @property
    def reviewers(self):
        queryset = self.review_set.all().values_list('owner__id',flat=True) # gett a quesety set of all the people that voted on this project, by owner id , flat converts (from obejects) to list
        return queryset

    # runs the calculation and updated the review count:
    @property # we can run it as an atribute and not a method
    def getVoteCount(self):
        # 1 calculate:
        reviews = self.review_set.all() # getting all the rewiews
        upVotes = reviews.filter(value='up').count() # getting the upvotes, and then we get the total of the upVotes
        totalVotes = reviews.count() # getting the total of all reviews
        #2 get thouse values
        ratio = (upVotes / totalVotes) * 100 # calculating the % to get the ratio
        self.vote_total = totalVotes # updating vote_total model filed 
        self.vote_ratio = ratio
        # 3 update the instance of it
        self.save()



class Review(models.Model):
    # Tuple:
    VOTE_TYPE = (
        ('up','Up Vote'),
        ('down','Down Vote'),
    )
    owner = models.ForeignKey(Profile,on_delete=models.CASCADE,null=True) #FK , oneToMany
    project = models.ForeignKey(Project,on_delete=models.CASCADE)  #FK
    # models.CASCADE deletes all the rewiews if the project is deleted
    # .SET_NULL
    body = models.TextField(null=True,blank=True)
    value = models.CharField(max_length=200,choices=VOTE_TYPE) # choices= is a parameter
    created = models.DateTimeField(auto_now_add=True)
    id = models.UUIDField(default=uuid.uuid4,unique=True,
                          primary_key=True,editable=False)
    
    # So what we're going to do is basically bind these two values here and we can never have a review in the database that has the same owner to the same project. So we just want to make sure that these are unique together:
    class Meta:
        unique_together =  [['owner','project']]  # So no instance of a review can have the same owner and the same project, and this is just going to make sure that nobody tries to cheat and leave a bunch of reviews for the same project.

    def __str__(self):
        return self.value
    
    # to update rewiew count after adding a vote:

    

class Tag(models.Model):
    name = models.CharField(max_length=200)
    created = models.DateTimeField(auto_now_add=True)
    id = models.UUIDField(default=uuid.uuid4,unique=True,
                          primary_key=True,editable=False)   
    
    def __str__(self):
        return self.name