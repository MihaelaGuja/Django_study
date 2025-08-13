from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from django.contrib.auth.models import User
from .models import Profile

# 

# the sender is going to be the model that actually sends this ; 
# the instance is going to be the instance of the model that actually triggered this or the object; 
# created is going to be very valuable; cl
# This is going to let us know it's simply going to be a true or false value


# every time a user gets created
def createProfile(sender,instance,created,**kargs):
    if created:
        user = instance # the user is going to be the instance(username), the instance is goint to be the sender
        # creates profile:
        profile = Profile.objects.create(
            user = user, # set the user to the user instance
            username = user.username, # anytime a user is created, we also want to give that profile name. So we just want a string representation of that. So it's almost like a stamp here to where we just duplicate it.
            email = user.email, # update email
            name = user.first_name, # So our profile is going to have a name attribute, but we're just going to pull that from user .first_name. 
        )


def  updateUser(sender,instance,created,**kwargs):
    profile = instance
    user = profile.user # from the instance getting user , we can go without request brcause its  OneToOne 

    if created == False: # So this is why we have to check the created method. We do not want to call this if this is the first instance of the profile. So if the profile is created for the first time, what will happen here is when a user is created, we have this method right here that creates a profile So this signal will be triggered. So the profile will be created and the user is created. Now if the user is created and we create a new profile, what will happen here? Well, this signal will actually be triggered. But if this is the first instance, we just want to ignore this, because if we don't, if we take this like that and backspace it, what will happen here is the user save method will be triggered. Then we're going to trigger this signal again and then this signal will be triggered again and again. And it will go into an infinite loop,
        user.first_name = profile.name 
        user.username = profile.username
        user.email = profile.email
        user.save()




#@receiver(post_save,sender=Profile)
def deleteUser(sender,instance,**kwargs):
    user = instance.user
    user.delete()


post_save.connect(createProfile, sender=User) # profile model if going to trger this
post_save.connect(updateUser,sender=Profile)
post_delete.connect(deleteUser,sender=Profile)