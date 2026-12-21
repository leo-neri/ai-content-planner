
class ContentCalendarDto:
    def __init__(self, week_start_date, week_end_date, content_items):
        self.week_start_date = week_start_date
        self.week_end_date = week_end_date
        self.content_items = content_items

    def to_dict(self):
        return {
            'week_start_date': self.week_start_date,
            'week_end_date': self.week_end_date,
            'content_items': self.content_items,
        }
