from enum import Enum

class ErrorCodes(Enum):
    DESCRIPTIONCANNOTBEBLANK = 'A description cannot be blank'
    BUSINESSDOESNOTEXIST = 'Business does not exist'
    POSTCREATIONFAILED = 'Post creation failed'
    NOIMAGESFOUND = 'No images found'
    COPYNOTFOUND = 'Copy not found'

class SuccessCodes(Enum):
    SAVE = 'Save'
    POSTCREATEDSUCCESSFULLY = 'Post created successfully'
