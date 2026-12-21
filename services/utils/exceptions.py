class DescriptionCannotBeBlank(Exception):
    def __init__(self, message):
        self.message = message