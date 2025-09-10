from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal
from enum import Enum


# Enums for status and type fields
class PostStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class PostType(str, Enum):
    TEXT = "text"
    PHOTO = "photo"
    VIDEO = "video"
    LINK = "link"
    EVENT = "event"


class CommentStatus(str, Enum):
    ACTIVE = "active"
    HIDDEN = "hidden"
    DELETED = "deleted"


class MessageType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    FILE = "file"


class FriendCategory(str, Enum):
    FAMILY = "family"
    CLOSE_FRIENDS = "close_friends"
    ACQUAINTANCES = "acquaintances"
    WORK = "work"
    COLLEGE = "college"
    CUSTOM = "custom"


class CampaignObjective(str, Enum):
    AWARENESS = "awareness"
    TRAFFIC = "traffic"
    ENGAGEMENT = "engagement"
    LEADS = "leads"
    SALES = "sales"
    APP_PROMOTION = "app_promotion"


class CampaignStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


# Persistent models (stored in database)
class Post(SQLModel, table=True):
    __tablename__ = "posts"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_post_id: str = Field(unique=True, max_length=100)
    content: str = Field(default="", max_length=10000)
    post_type: PostType = Field(default=PostType.TEXT)
    status: PostStatus = Field(default=PostStatus.ACTIVE)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    published_at: datetime

    # Engagement metrics
    likes_count: int = Field(default=0)
    comments_count: int = Field(default=0)
    shares_count: int = Field(default=0)
    reactions_count: int = Field(default=0)
    reach: int = Field(default=0)
    impressions: int = Field(default=0)

    # Media URLs and metadata
    media_urls: List[str] = Field(default=[], sa_column=Column(JSON))
    post_metadata: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Archive information
    archived_at: Optional[datetime] = Field(default=None)
    archived_reason: Optional[str] = Field(default=None, max_length=500)

    # Relationships
    comments: List["Comment"] = Relationship(back_populates="post")


class Comment(SQLModel, table=True):
    __tablename__ = "comments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_comment_id: str = Field(unique=True, max_length=100)
    post_id: int = Field(foreign_key="posts.id")
    parent_comment_id: Optional[int] = Field(default=None, foreign_key="comments.id")

    author_name: str = Field(max_length=255)
    author_facebook_id: str = Field(max_length=100)
    content: str = Field(max_length=8000)
    status: CommentStatus = Field(default=CommentStatus.ACTIVE)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    published_at: datetime

    # Moderation
    is_spam: bool = Field(default=False)
    is_hidden: bool = Field(default=False)
    moderator_notes: Optional[str] = Field(default=None, max_length=1000)

    # Engagement
    likes_count: int = Field(default=0)
    replies_count: int = Field(default=0)

    # Relationships
    post: Post = Relationship(back_populates="comments")
    parent_comment: Optional["Comment"] = Relationship(back_populates="replies")
    replies: List["Comment"] = Relationship(back_populates="parent_comment")


class Message(SQLModel, table=True):
    __tablename__ = "messages"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_message_id: str = Field(unique=True, max_length=100)
    conversation_id: str = Field(max_length=100)

    sender_name: str = Field(max_length=255)
    sender_facebook_id: str = Field(max_length=100)
    recipient_name: str = Field(max_length=255)
    recipient_facebook_id: str = Field(max_length=100)

    content: str = Field(max_length=10000)
    message_type: MessageType = Field(default=MessageType.TEXT)

    sent_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Media and attachments
    attachment_urls: List[str] = Field(default=[], sa_column=Column(JSON))
    message_metadata: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Message status
    is_read: bool = Field(default=False)
    is_archived: bool = Field(default=False)


class Friend(SQLModel, table=True):
    __tablename__ = "friends"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_id: str = Field(unique=True, max_length=100)
    name: str = Field(max_length=255)
    username: Optional[str] = Field(default=None, max_length=100)

    # Profile information
    profile_picture_url: Optional[str] = Field(default=None, max_length=500)
    location: Optional[str] = Field(default=None, max_length=255)
    work: Optional[str] = Field(default=None, max_length=255)
    education: Optional[str] = Field(default=None, max_length=255)

    # Friendship details
    friends_since: Optional[datetime] = Field(default=None)
    category: FriendCategory = Field(default=FriendCategory.ACQUAINTANCES)
    custom_category: Optional[str] = Field(default=None, max_length=100)

    # Contact information
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)

    # Interaction metrics
    mutual_friends_count: int = Field(default=0)
    interaction_score: int = Field(default=0)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class PageInsight(SQLModel, table=True):
    __tablename__ = "page_insights"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    page_id: str = Field(max_length=100)
    page_name: str = Field(max_length=255)

    # Date range for metrics
    date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Reach metrics
    page_reach: int = Field(default=0)
    page_reach_organic: int = Field(default=0)
    page_reach_paid: int = Field(default=0)
    page_impressions: int = Field(default=0)
    page_impressions_organic: int = Field(default=0)
    page_impressions_paid: int = Field(default=0)

    # Engagement metrics
    page_likes: int = Field(default=0)
    page_unlikes: int = Field(default=0)
    page_follows: int = Field(default=0)
    page_unfollows: int = Field(default=0)
    page_engagement: int = Field(default=0)

    # Post metrics
    page_posts_count: int = Field(default=0)
    page_post_engagements: int = Field(default=0)

    # Video metrics
    page_video_views: int = Field(default=0)
    page_video_complete_views: int = Field(default=0)

    # Demographics data
    demographics: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Additional metrics
    page_fans: int = Field(default=0)
    page_fans_online: int = Field(default=0)


class AdCampaign(SQLModel, table=True):
    __tablename__ = "ad_campaigns"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_campaign_id: str = Field(unique=True, max_length=100)
    name: str = Field(max_length=255)
    objective: CampaignObjective
    status: CampaignStatus = Field(default=CampaignStatus.ACTIVE)

    # Campaign dates
    start_date: datetime
    end_date: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Budget information
    daily_budget: Optional[Decimal] = Field(default=None, decimal_places=2)
    lifetime_budget: Optional[Decimal] = Field(default=None, decimal_places=2)

    # Relationships
    ad_sets: List["AdSet"] = Relationship(back_populates="campaign")


class AdSet(SQLModel, table=True):
    __tablename__ = "ad_sets"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_ad_set_id: str = Field(unique=True, max_length=100)
    campaign_id: int = Field(foreign_key="ad_campaigns.id")
    name: str = Field(max_length=255)
    status: CampaignStatus = Field(default=CampaignStatus.ACTIVE)

    # Ad set dates
    start_date: datetime
    end_date: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Budget and bidding
    daily_budget: Optional[Decimal] = Field(default=None, decimal_places=2)
    lifetime_budget: Optional[Decimal] = Field(default=None, decimal_places=2)
    bid_strategy: Optional[str] = Field(default=None, max_length=100)

    # Targeting information
    targeting: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Relationships
    campaign: AdCampaign = Relationship(back_populates="ad_sets")
    ads: List["Ad"] = Relationship(back_populates="ad_set")


class Ad(SQLModel, table=True):
    __tablename__ = "ads"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    facebook_ad_id: str = Field(unique=True, max_length=100)
    ad_set_id: int = Field(foreign_key="ad_sets.id")
    name: str = Field(max_length=255)
    status: CampaignStatus = Field(default=CampaignStatus.ACTIVE)

    # Ad creative
    headline: Optional[str] = Field(default=None, max_length=500)
    description: Optional[str] = Field(default=None, max_length=2000)
    call_to_action: Optional[str] = Field(default=None, max_length=100)

    # Media
    image_urls: List[str] = Field(default=[], sa_column=Column(JSON))
    video_url: Optional[str] = Field(default=None, max_length=500)

    # Dates
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    ad_set: AdSet = Relationship(back_populates="ads")
    performance_metrics: List["AdPerformance"] = Relationship(back_populates="ad")


class AdPerformance(SQLModel, table=True):
    __tablename__ = "ad_performance"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    ad_id: int = Field(foreign_key="ads.id")
    date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Spend metrics
    spend: Decimal = Field(default=Decimal("0"), decimal_places=2)

    # Impression metrics
    impressions: int = Field(default=0)
    reach: int = Field(default=0)
    frequency: Decimal = Field(default=Decimal("0"), decimal_places=2)

    # Click metrics
    clicks: int = Field(default=0)
    click_through_rate: Decimal = Field(default=Decimal("0"), decimal_places=4)
    cost_per_click: Decimal = Field(default=Decimal("0"), decimal_places=2)

    # Conversion metrics
    conversions: int = Field(default=0)
    conversion_rate: Decimal = Field(default=Decimal("0"), decimal_places=4)
    cost_per_conversion: Decimal = Field(default=Decimal("0"), decimal_places=2)

    # Additional metrics
    cost_per_mille: Decimal = Field(default=Decimal("0"), decimal_places=2)  # CPM
    return_on_ad_spend: Decimal = Field(default=Decimal("0"), decimal_places=4)  # ROAS

    # Engagement metrics
    likes: int = Field(default=0)
    comments: int = Field(default=0)
    shares: int = Field(default=0)
    saves: int = Field(default=0)

    # Video metrics (if applicable)
    video_views: int = Field(default=0)
    video_views_25_percent: int = Field(default=0)
    video_views_50_percent: int = Field(default=0)
    video_views_75_percent: int = Field(default=0)
    video_views_100_percent: int = Field(default=0)

    # Relationships
    ad: Ad = Relationship(back_populates="performance_metrics")


# Non-persistent schemas (for validation, forms, API requests/responses)
class PostCreate(SQLModel, table=False):
    facebook_post_id: str = Field(max_length=100)
    content: str = Field(default="", max_length=10000)
    post_type: PostType = Field(default=PostType.TEXT)
    published_at: datetime
    likes_count: int = Field(default=0)
    comments_count: int = Field(default=0)
    shares_count: int = Field(default=0)
    reactions_count: int = Field(default=0)
    reach: int = Field(default=0)
    impressions: int = Field(default=0)
    media_urls: List[str] = Field(default=[])
    post_metadata: Dict[str, Any] = Field(default={})


class PostUpdate(SQLModel, table=False):
    content: Optional[str] = Field(default=None, max_length=10000)
    status: Optional[PostStatus] = Field(default=None)
    archived_reason: Optional[str] = Field(default=None, max_length=500)


class PostFilter(SQLModel, table=False):
    start_date: Optional[datetime] = Field(default=None)
    end_date: Optional[datetime] = Field(default=None)
    content_search: Optional[str] = Field(default=None, max_length=500)
    post_type: Optional[PostType] = Field(default=None)
    status: Optional[PostStatus] = Field(default=None)
    min_engagement: Optional[int] = Field(default=None)


class CommentCreate(SQLModel, table=False):
    facebook_comment_id: str = Field(max_length=100)
    post_id: int
    parent_comment_id: Optional[int] = Field(default=None)
    author_name: str = Field(max_length=255)
    author_facebook_id: str = Field(max_length=100)
    content: str = Field(max_length=8000)
    published_at: datetime
    likes_count: int = Field(default=0)
    replies_count: int = Field(default=0)


class CommentUpdate(SQLModel, table=False):
    status: Optional[CommentStatus] = Field(default=None)
    is_spam: Optional[bool] = Field(default=None)
    is_hidden: Optional[bool] = Field(default=None)
    moderator_notes: Optional[str] = Field(default=None, max_length=1000)


class MessageCreate(SQLModel, table=False):
    facebook_message_id: str = Field(max_length=100)
    conversation_id: str = Field(max_length=100)
    sender_name: str = Field(max_length=255)
    sender_facebook_id: str = Field(max_length=100)
    recipient_name: str = Field(max_length=255)
    recipient_facebook_id: str = Field(max_length=100)
    content: str = Field(max_length=10000)
    message_type: MessageType = Field(default=MessageType.TEXT)
    sent_at: datetime
    attachment_urls: List[str] = Field(default=[])
    message_metadata: Dict[str, Any] = Field(default={})


class MessageFilter(SQLModel, table=False):
    sender_facebook_id: Optional[str] = Field(default=None, max_length=100)
    recipient_facebook_id: Optional[str] = Field(default=None, max_length=100)
    start_date: Optional[datetime] = Field(default=None)
    end_date: Optional[datetime] = Field(default=None)
    keyword_search: Optional[str] = Field(default=None, max_length=500)
    message_type: Optional[MessageType] = Field(default=None)
    conversation_id: Optional[str] = Field(default=None, max_length=100)


class FriendCreate(SQLModel, table=False):
    facebook_id: str = Field(max_length=100)
    name: str = Field(max_length=255)
    username: Optional[str] = Field(default=None, max_length=100)
    profile_picture_url: Optional[str] = Field(default=None, max_length=500)
    location: Optional[str] = Field(default=None, max_length=255)
    work: Optional[str] = Field(default=None, max_length=255)
    education: Optional[str] = Field(default=None, max_length=255)
    friends_since: Optional[datetime] = Field(default=None)
    category: FriendCategory = Field(default=FriendCategory.ACQUAINTANCES)
    custom_category: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    mutual_friends_count: int = Field(default=0)


class FriendUpdate(SQLModel, table=False):
    category: Optional[FriendCategory] = Field(default=None)
    custom_category: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)


class PageInsightCreate(SQLModel, table=False):
    page_id: str = Field(max_length=100)
    page_name: str = Field(max_length=255)
    date: datetime
    page_reach: int = Field(default=0)
    page_reach_organic: int = Field(default=0)
    page_reach_paid: int = Field(default=0)
    page_impressions: int = Field(default=0)
    page_impressions_organic: int = Field(default=0)
    page_impressions_paid: int = Field(default=0)
    page_likes: int = Field(default=0)
    page_unlikes: int = Field(default=0)
    page_follows: int = Field(default=0)
    page_unfollows: int = Field(default=0)
    page_engagement: int = Field(default=0)
    page_posts_count: int = Field(default=0)
    page_post_engagements: int = Field(default=0)
    page_video_views: int = Field(default=0)
    page_video_complete_views: int = Field(default=0)
    demographics: Dict[str, Any] = Field(default={})
    page_fans: int = Field(default=0)
    page_fans_online: int = Field(default=0)


class AdCampaignCreate(SQLModel, table=False):
    facebook_campaign_id: str = Field(max_length=100)
    name: str = Field(max_length=255)
    objective: CampaignObjective
    status: CampaignStatus = Field(default=CampaignStatus.ACTIVE)
    start_date: datetime
    end_date: Optional[datetime] = Field(default=None)
    daily_budget: Optional[Decimal] = Field(default=None, decimal_places=2)
    lifetime_budget: Optional[Decimal] = Field(default=None, decimal_places=2)


class AdPerformanceCreate(SQLModel, table=False):
    ad_id: int
    date: datetime
    spend: Decimal = Field(default=Decimal("0"), decimal_places=2)
    impressions: int = Field(default=0)
    reach: int = Field(default=0)
    frequency: Decimal = Field(default=Decimal("0"), decimal_places=2)
    clicks: int = Field(default=0)
    click_through_rate: Decimal = Field(default=Decimal("0"), decimal_places=4)
    cost_per_click: Decimal = Field(default=Decimal("0"), decimal_places=2)
    conversions: int = Field(default=0)
    conversion_rate: Decimal = Field(default=Decimal("0"), decimal_places=4)
    cost_per_conversion: Decimal = Field(default=Decimal("0"), decimal_places=2)
    cost_per_mille: Decimal = Field(default=Decimal("0"), decimal_places=2)
    return_on_ad_spend: Decimal = Field(default=Decimal("0"), decimal_places=4)
    likes: int = Field(default=0)
    comments: int = Field(default=0)
    shares: int = Field(default=0)
    saves: int = Field(default=0)
    video_views: int = Field(default=0)
    video_views_25_percent: int = Field(default=0)
    video_views_50_percent: int = Field(default=0)
    video_views_75_percent: int = Field(default=0)
    video_views_100_percent: int = Field(default=0)


class CampaignPerformanceFilter(SQLModel, table=False):
    campaign_id: Optional[int] = Field(default=None)
    ad_set_id: Optional[int] = Field(default=None)
    ad_id: Optional[int] = Field(default=None)
    start_date: Optional[datetime] = Field(default=None)
    end_date: Optional[datetime] = Field(default=None)
    min_spend: Optional[Decimal] = Field(default=None, decimal_places=2)
    max_spend: Optional[Decimal] = Field(default=None, decimal_places=2)
    min_conversions: Optional[int] = Field(default=None)
