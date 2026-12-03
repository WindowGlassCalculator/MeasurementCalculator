
from django.db import models


class CalculationHistory(models.Model):

    # जुनी History
    width = models.CharField(max_length=20)
    height = models.CharField(max_length=20)

    bearing_patti = models.CharField(max_length=20)
    handle_interlock = models.CharField(max_length=20)

    glass_bearing_patti = models.CharField(max_length=20)
    glass_handle_interlock = models.CharField(max_length=20)

    # नवीन चार बाजूंची मोजमापे
    top_size = models.CharField(max_length=20, blank=True, default="")
    bottom_size = models.CharField(max_length=20, blank=True, default="")
    left_size = models.CharField(max_length=20, blank=True, default="")
    right_size = models.CharField(max_length=20, blank=True, default="")

    # चार बाजूंचे निकाल
    top_result = models.CharField(max_length=20, blank=True, default="")
    bottom_result = models.CharField(max_length=20, blank=True, default="")
    left_result = models.CharField(max_length=20, blank=True, default="")
    right_result = models.CharField(max_length=20, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Width: {self.width}, Height: {self.height}"
