from rest_framework.pagination import PageNumberPagination

from .responses import SuccessResponse


class CustomPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data):
        return SuccessResponse(
            data={
                "results": data,
                "pagination": {
                    "current_page": self.page.number,
                    "total_pages": self.page.paginator.num_pages,
                    "total_items": self.page.paginator.count,
                    "items_per_page": self.get_page_size(self.request),
                },
            }
        )
