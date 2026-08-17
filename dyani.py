from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict


# --------------------------------------------------------------------------
# Enums
# --------------------------------------------------------------------------

class TransactionType(str, Enum):
    SALE = "Sale"
    DONATION = "Donation"
    EXCHANGE = "Exchange"


class TransactionStatus(str, Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"


class SortOption(str, Enum):
    NEWEST = "Newest first"
    OLDEST = "Oldest first"
    HIGHEST = "Highest rating"
    LOWEST = "Lowest rating"


class RatingFilter(str, Enum):
    ALL = "All"
    FIVE = "5 star"
    FOUR_PLUS = "4 star & above"
    POSITIVE = "Positive (>=4)"
    NEGATIVE = "Negative (<=2)"


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------

@dataclass
class Transaction:
    id: int
    buyer_id: int
    owner_id: int
    ttype: TransactionType
    status: TransactionStatus
    date: str


@dataclass
class Review:
    id: int
    transaction_id: int
    reviewer_id: int
    reviewee_id: int
    rating: int
    feedback: Optional[str]
    created_at: str
    updated_at: str
    deleted: bool = False


# --------------------------------------------------------------------------
# Custom exceptions
# --------------------------------------------------------------------------

class ReviewError(Exception):
    pass


class TransactionNotCompletedError(ReviewError):
    pass


class UnauthorizedReviewerError(ReviewError):
    pass


class DuplicateReviewError(ReviewError):
    pass


class InvalidRatingError(ReviewError):
    pass


class ReviewNotFoundError(ReviewError):
    pass


class PermissionDeniedError(ReviewError):
    pass


# --------------------------------------------------------------------------
# Core in-memory logic
# --------------------------------------------------------------------------

class ReviewSystem:
    def __init__(self):
        self.users: Dict[int, str] = {}
        self.transactions: Dict[int, Transaction] = {}
        self.reviews: Dict[int, Review] = {}
        self._next_txn_id = 1
        self._next_review_id = 1

    def add_user(self, user_id: int, name: str):
        self.users[user_id] = name

    def add_transaction(
        self,
        buyer_id: int,
        owner_id: int,
        ttype: TransactionType,
        status: TransactionStatus = TransactionStatus.COMPLETED
    ) -> int:
        txn_id = self._next_txn_id
        self._next_txn_id += 1
        self.transactions[txn_id] = Transaction(
            id=txn_id,
            buyer_id=buyer_id,
            owner_id=owner_id,
            ttype=ttype,
            status=status,
            date=datetime.now().strftime("%Y-%m-%d %H:%M"),
        )
        return txn_id

    def submit_rating(
        self,
        transaction_id: int,
        reviewer_id: int,
        rating: int,
        feedback: Optional[str] = None
    ) -> Review:
        if rating not in (1, 2, 3, 4, 5):
            raise InvalidRatingError("Rating must be between 1 and 5 stars")

        txn = self.transactions.get(transaction_id)
        if txn is None:
            raise ReviewError("Transaction does not exist")

        if txn.status != TransactionStatus.COMPLETED:
            raise TransactionNotCompletedError(
                "Ratings are only allowed after a completed Sale, Donation, or Exchange"
            )

        if reviewer_id not in (txn.buyer_id, txn.owner_id):
            raise UnauthorizedReviewerError("Only transaction participants may leave a review")

        reviewee_id = txn.owner_id if reviewer_id == txn.buyer_id else txn.buyer_id

        for r in self.reviews.values():
            if r.transaction_id == transaction_id and r.reviewer_id == reviewer_id and not r.deleted:
                raise DuplicateReviewError("You have already reviewed this transaction")

        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        review = Review(
            id=self._next_review_id,
            transaction_id=transaction_id,
            reviewer_id=reviewer_id,
            reviewee_id=reviewee_id,
            rating=rating,
            feedback=feedback,
            created_at=now,
            updated_at=now,
        )
        self.reviews[review.id] = review
        self._next_review_id += 1
        return review

    def update_review(
        self,
        review_id: int,
        requester_id: int,
        new_rating: Optional[int] = None,
        new_feedback: Optional[str] = None
    ) -> Review:
        review = self.reviews.get(review_id)
        if review is None or review.deleted:
            raise ReviewNotFoundError("Review not found")

        if review.reviewer_id != requester_id:
            raise PermissionDeniedError("Only the original reviewer can edit this review")

        if new_rating is not None:
            if new_rating not in (1, 2, 3, 4, 5):
                raise InvalidRatingError("Rating must be between 1 and 5 stars")
            review.rating = new_rating

        if new_feedback is not None:
            review.feedback = new_feedback

        review.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        return review

    def delete_feedback(self, review_id: int, requester_id: int) -> Review:
        review = self.reviews.get(review_id)
        if review is None or review.deleted:
            raise ReviewNotFoundError("Review not found")

        if review.reviewer_id != requester_id:
            raise PermissionDeniedError("Only the original reviewer can delete this feedback")

        review.feedback = None
        review.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        return review

    def get_rating_summary(self, user_id: int):
        ratings = [
            r.rating for r in self.reviews.values()
            if r.reviewee_id == user_id and not r.deleted
        ]
        if not ratings:
            return 0.0, 0
        return round(sum(ratings) / len(ratings), 2), len(ratings)

    def get_reviews(
        self,
        user_id: int,
        sort_by: SortOption = SortOption.NEWEST,
        rating_filter: RatingFilter = RatingFilter.ALL,
        keyword: str = ""
    ) -> List[Review]:
        results = [
            r for r in self.reviews.values()
            if r.reviewee_id == user_id and not r.deleted
        ]

        if rating_filter == RatingFilter.FIVE:
            results = [r for r in results if r.rating == 5]
        elif rating_filter == RatingFilter.FOUR_PLUS:
            results = [r for r in results if r.rating >= 4]
        elif rating_filter == RatingFilter.POSITIVE:
            results = [r for r in results if r.rating >= 4]
        elif rating_filter == RatingFilter.NEGATIVE:
            results = [r for r in results if r.rating <= 2]

        if keyword:
            kw = keyword.lower()
            results = [r for r in results if r.feedback and kw in r.feedback.lower()]

        if sort_by == SortOption.NEWEST:
            results.sort(key=lambda r: r.created_at, reverse=True)
        elif sort_by == SortOption.OLDEST:
            results.sort(key=lambda r: r.created_at)
        elif sort_by == SortOption.HIGHEST:
            results.sort(key=lambda r: r.rating, reverse=True)
        elif sort_by == SortOption.LOWEST:
            results.sort(key=lambda r: r.rating)

        return results

    def name_of(self, user_id: int) -> str:
        return self.users.get(user_id, f"User {user_id}")


# --------------------------------------------------------------------------
# Example usage
# --------------------------------------------------------------------------

if __name__ == "__main__":
    system = ReviewSystem()

    system.add_user(1, "Riya")
    system.add_user(2, "Dnyaneshwar")

    txn_id = system.add_transaction(
        buyer_id=1,
        owner_id=2,
        ttype=TransactionType.SALE,
        status=TransactionStatus.COMPLETED
    )

    review = system.submit_rating(txn_id, reviewer_id=1, rating=5, feedback="Excellent experience")
    print("Review submitted:", review)

    avg, total = system.get_rating_summary(2)
    print("Rating summary:", avg, total)

    reviews = system.get_reviews(2)
    print("Reviews:", reviews)