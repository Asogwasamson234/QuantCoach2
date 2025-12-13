"""
Advanced Action Item Tracking and Progress Monitoring System

Tracks trader's progress on recommendations over time with analytics,
predictive insights, and gamification features.
"""

import json
import uuid
from pathlib import Path
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum
import statistics
from collections import defaultdict, Counter
import pandas as pd
import numpy as np
from dateutil.parser import parse as parse_date
import logging

logger = logging.getLogger(__name__)


class PriorityLevel(Enum):
    """Action item priority levels."""

    CRITICAL = ("CRITICAL", 5, "🔴", "Immediate action required")
    HIGH = ("HIGH", 4, "🟠", "Address within 1-2 days")
    MEDIUM = ("MEDIUM", 3, "🟡", "Address within 1 week")
    LOW = ("LOW", 2, "🟢", "Address when possible")
    INFO = ("INFO", 1, "🔵", "Informational, no urgency")

    def __init__(self, label, value, icon, description):
        self.label = label
        self.value = value
        self.icon = icon
        self.description = description


class Status(Enum):
    """Action item status states."""

    NOT_STARTED = ("Not Started", 0, "⭕", "Item created but not started")
    IN_PROGRESS = ("In Progress", 25, "🔄", "Work has begun")
    BLOCKED = ("Blocked", 50, "🚫", "Waiting on external factors")
    NEARLY_DONE = ("Nearly Done", 90, "⏳", "Final stages of completion")
    COMPLETED = ("Completed", 100, "✅", "Successfully completed")
    DEFERRED = ("Deferred", 10, "📅", "Postponed to later date")
    CANCELLED = ("Cancelled", 0, "❌", "No longer relevant")
    FAILED = ("Failed", 0, "💥", "Attempted but unsuccessful")

    def __init__(self, label, default_progress, icon, description):
        self.label = label
        self.default_progress = default_progress
        self.icon = icon
        self.description = description


class Category(Enum):
    """Action item categories."""

    TRADING_STRATEGY = "Trading Strategy"
    RISK_MANAGEMENT = "Risk Management"
    PSYCHOLOGY = "Psychology & Mindset"
    EDUCATION = "Education & Learning"
    TECHNOLOGY = "Technology & Tools"
    ROUTINE = "Daily Routine"
    REVIEW = "Performance Review"
    GOAL_SETTING = "Goal Setting"
    BACKTESTING = "Backtesting"
    COMMUNITY = "Community & Networking"
    BUSINESS = "Trading Business"
    OTHER = "Other"


class DifficultyLevel(Enum):
    """Task difficulty levels."""

    TRIVIAL = ("Trivial", 1, "5-15 minutes")
    EASY = ("Easy", 2, "15-60 minutes")
    MODERATE = ("Moderate", 3, "1-3 hours")
    HARD = ("Hard", 4, "3-8 hours")
    VERY_HARD = ("Very Hard", 5, "8+ hours")
    EPIC = ("Epic", 6, "Multi-day project")

    def __init__(self, label, value, time_estimate):
        self.label = label
        self.value = value
        self.time_estimate = time_estimate


@dataclass
class ActionItem:
    """Data class for action items."""

    id: str
    title: str
    description: Optional[str] = None
    priority: PriorityLevel = PriorityLevel.MEDIUM
    status: Status = Status.NOT_STARTED
    category: Category = Category.TRADING_STRATEGY
    difficulty: DifficultyLevel = DifficultyLevel.MODERATE
    progress: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)  # IDs of dependent items
    blockers: List[str] = field(default_factory=list)  # Reasons why blocked
    notes: List[Dict[str, Any]] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    recurrence: Optional[Dict[str, Any]] = None  # For recurring tasks
    impact_score: int = 5  # 1-10 impact on trading performance
    confidence_score: int = 7  # 1-10 confidence in recommendation
    reminder_days: List[int] = field(
        default_factory=list
    )  # Days before deadline to remind

    def __post_init__(self):
        """Initialize derived fields."""
        if self.status == Status.COMPLETED and self.progress < 100:
            self.progress = 100
        elif self.status != Status.COMPLETED and self.progress >= 100:
            self.status = Status.COMPLETED
            self.completed_at = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        data = asdict(self)
        data["priority"] = self.priority.label
        data["status"] = self.status.label
        data["category"] = self.category.value
        data["difficulty"] = self.difficulty.label
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        if self.deadline:
            data["deadline"] = self.deadline.isoformat()
        if self.completed_at:
            data["completed_at"] = self.completed_at.isoformat()
        return data


@dataclass
class ProgressCheckpoint:
    """Data class for progress checkpoints."""

    timestamp: datetime
    progress: int
    notes: str
    metrics: Optional[Dict[str, Any]] = None


class ActionItemTracker:
    """Advanced action item tracker with analytics and insights."""

    def __init__(self, storage_path: Optional[str] = None):
        """Initialize tracker with persistent storage.

        Args:
            storage_path: Path to JSON file for storing action items.
                         Defaults to 'action_items.json' in current directory.
        """
        self.storage_path = Path(storage_path or "action_items.json")
        self.items: Dict[str, ActionItem] = self._load_items()
        self.progress_history: Dict[str, List[ProgressCheckpoint]] = defaultdict(list)
        self._load_progress_history()

    def _load_items(self) -> Dict[str, ActionItem]:
        """Load action items from storage and convert to ActionItem objects."""
        if not self.storage_path.exists():
            return {}

        try:
            with open(self.storage_path, "r") as f:
                data = json.load(f)

            items = {}
            for item_id, item_data in data.get("items", {}).items():
                try:
                    # Convert string enums back to Enum objects
                    item_data["priority"] = PriorityLevel[item_data["priority"]]
                    item_data["status"] = Status[
                        item_data["status"].upper().replace(" ", "_")
                    ]
                    item_data["category"] = Category(item_data["category"])
                    item_data["difficulty"] = DifficultyLevel[
                        item_data["difficulty"].upper().replace(" ", "_")
                    ]

                    # Parse datetime strings
                    item_data["created_at"] = parse_date(item_data["created_at"])
                    item_data["updated_at"] = parse_date(item_data["updated_at"])
                    if item_data.get("deadline"):
                        item_data["deadline"] = parse_date(item_data["deadline"])
                    if item_data.get("completed_at"):
                        item_data["completed_at"] = parse_date(
                            item_data["completed_at"]
                        )

                    items[item_id] = ActionItem(**item_data)
                except Exception as e:
                    logger.warning(f"Error loading item {item_id}: {e}")
                    continue

            return items

        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error loading items from {self.storage_path}: {e}")
            return {}

    def _load_progress_history(self):
        """Load progress history from storage."""
        if not self.storage_path.exists():
            return

        try:
            with open(self.storage_path, "r") as f:
                data = json.load(f)

            history_data = data.get("progress_history", {})
            for item_id, checkpoints in history_data.items():
                for checkpoint in checkpoints:
                    try:
                        self.progress_history[item_id].append(
                            ProgressCheckpoint(
                                timestamp=parse_date(checkpoint["timestamp"]),
                                progress=checkpoint["progress"],
                                notes=checkpoint["notes"],
                                metrics=checkpoint.get("metrics"),
                            )
                        )
                    except Exception as e:
                        logger.warning(f"Error loading checkpoint for {item_id}: {e}")

        except Exception as e:
            logger.error(f"Error loading progress history: {e}")

    def _save_items(self) -> None:
        """Save action items and progress history to storage."""
        try:
            # Prepare data
            data = {
                "items": {
                    item_id: item.to_dict() for item_id, item in self.items.items()
                },
                "progress_history": {
                    item_id: [
                        {
                            "timestamp": cp.timestamp.isoformat(),
                            "progress": cp.progress,
                            "notes": cp.notes,
                            "metrics": cp.metrics,
                        }
                        for cp in checkpoints
                    ]
                    for item_id, checkpoints in self.progress_history.items()
                },
                "metadata": {
                    "last_saved": datetime.now().isoformat(),
                    "total_items": len(self.items),
                    "completed_items": len(self.get_completed_items()),
                    "version": "2.0.0",
                },
            }

            # Ensure directory exists
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)

            # Save to file
            with open(self.storage_path, "w") as f:
                json.dump(data, f, indent=2, default=str)

            logger.info(f"Saved {len(self.items)} items to {self.storage_path}")

        except Exception as e:
            logger.error(f"Error saving items: {e}")
            raise

    def add_item(
        self,
        title: str,
        description: Optional[str] = None,
        priority: PriorityLevel = PriorityLevel.MEDIUM,
        category: Category = Category.TRADING_STRATEGY,
        difficulty: DifficultyLevel = DifficultyLevel.MODERATE,
        deadline: Optional[datetime] = None,
        estimated_hours: Optional[float] = None,
        tags: Optional[List[str]] = None,
        impact_score: int = 5,
        confidence_score: int = 7,
        recurrence: Optional[Dict[str, Any]] = None,
        dependencies: Optional[List[str]] = None,
    ) -> ActionItem:
        """Add a new action item with comprehensive details.

        Args:
            title: Item title/description
            description: Detailed description of the item
            priority: Priority level
            category: Item category
            difficulty: Estimated difficulty
            deadline: Optional deadline
            estimated_hours: Estimated time to complete
            tags: Optional tags for categorization
            impact_score: 1-10 impact on trading performance
            confidence_score: 1-10 confidence in recommendation
            recurrence: For recurring tasks (e.g., {"type": "weekly", "interval": 1})
            dependencies: IDs of items that must be completed first

        Returns:
            Created ActionItem object
        """
        item_id = f"AI_{uuid.uuid4().hex[:8].upper()}"

        # Auto-calculate estimated hours based on difficulty if not provided
        if estimated_hours is None:
            estimated_hours = self._estimate_hours_from_difficulty(difficulty)

        item = ActionItem(
            id=item_id,
            title=title,
            description=description,
            priority=priority,
            category=category,
            difficulty=difficulty,
            deadline=deadline,
            estimated_hours=estimated_hours,
            tags=tags or [],
            dependencies=dependencies or [],
            impact_score=impact_score,
            confidence_score=confidence_score,
            recurrence=recurrence,
        )

        self.items[item_id] = item
        self._save_items()

        logger.info(f"Added new action item: {item_id} - {title}")
        return item

    def add_item_from_recommendation(
        self, recommendation: Dict[str, Any]
    ) -> ActionItem:
        """Create action item from a recommendation dictionary.

        Args:
            recommendation: Recommendation dict from strategy advisor

        Returns:
            Created ActionItem
        """
        # Extract fields from recommendation
        title = recommendation.get("action", "No action specified")
        description = (
            f"{recommendation.get('finding', '')}\n\n{recommendation.get('reason', '')}"
        )

        # Map priority
        priority_map = {
            "CRITICAL": PriorityLevel.CRITICAL,
            "HIGH": PriorityLevel.HIGH,
            "MEDIUM": PriorityLevel.MEDIUM,
            "LOW": PriorityLevel.LOW,
        }
        priority = priority_map.get(
            recommendation.get("priority", "MEDIUM"), PriorityLevel.MEDIUM
        )

        # Determine category based on area
        area = recommendation.get("area", "General")
        category = self._map_area_to_category(area)

        # Estimate difficulty based on expected impact
        expected_impact = recommendation.get("expected_impact", "MEDIUM")
        difficulty = self._estimate_difficulty_from_impact(expected_impact)

        # Calculate deadline (e.g., 7 days for HIGH, 14 days for MEDIUM, 30 days for LOW)
        days_map = {
            PriorityLevel.CRITICAL: 2,
            PriorityLevel.HIGH: 7,
            PriorityLevel.MEDIUM: 14,
            PriorityLevel.LOW: 30,
        }
        deadline = datetime.now() + timedelta(days=days_map.get(priority, 14))

        # Extract tags
        tags = []
        if area:
            tags.append(area.lower().replace(" ", "_"))
        if expected_impact:
            tags.append(f"impact_{expected_impact.lower()}")

        return self.add_item(
            title=title,
            description=description,
            priority=priority,
            category=category,
            difficulty=difficulty,
            deadline=deadline,
            tags=tags,
            impact_score=self._calculate_impact_score(recommendation),
            confidence_score=self._calculate_confidence_score(recommendation),
        )

    def _map_area_to_category(self, area: str) -> Category:
        """Map recommendation area to action item category."""
        mapping = {
            "Risk Management": Category.RISK_MANAGEMENT,
            "Psychology": Category.PSYCHOLOGY,
            "Position Sizing": Category.RISK_MANAGEMENT,
            "Entry/Exit": Category.TRADING_STRATEGY,
            "Strategy": Category.TRADING_STRATEGY,
            "Discipline": Category.PSYCHOLOGY,
            "Education": Category.EDUCATION,
            "Review": Category.REVIEW,
            "Goal Setting": Category.GOAL_SETTING,
            "Backtesting": Category.BACKTESTING,
        }
        return mapping.get(area, Category.OTHER)

    def _estimate_difficulty_from_impact(self, impact: str) -> DifficultyLevel:
        """Estimate difficulty based on expected impact."""
        mapping = {
            "HIGH": DifficultyLevel.HARD,
            "MEDIUM": DifficultyLevel.MODERATE,
            "LOW": DifficultyLevel.EASY,
        }
        return mapping.get(impact.upper(), DifficultyLevel.MODERATE)

    def _calculate_impact_score(self, recommendation: Dict[str, Any]) -> int:
        """Calculate impact score (1-10) from recommendation."""
        impact_map = {"HIGH": 9, "MEDIUM": 6, "LOW": 3}
        expected_impact = recommendation.get("expected_impact", "MEDIUM")
        base_score = impact_map.get(expected_impact.upper(), 5)

        # Adjust based on priority
        priority = recommendation.get("priority", "MEDIUM")
        if priority == "CRITICAL":
            return min(10, base_score + 2)
        elif priority == "HIGH":
            return min(10, base_score + 1)
        return base_score

    def _calculate_confidence_score(self, recommendation: Dict[str, Any]) -> int:
        """Calculate confidence score (1-10) from recommendation."""
        # Base confidence from recommendation source
        base_score = 7

        # Adjust based on data quality (if available)
        confidence = recommendation.get("confidence", 0.8)
        return min(10, int(base_score * confidence))

    def _estimate_hours_from_difficulty(self, difficulty: DifficultyLevel) -> float:
        """Estimate hours based on difficulty level."""
        estimates = {
            DifficultyLevel.TRIVIAL: 0.25,  # 15 minutes
            DifficultyLevel.EASY: 0.75,  # 45 minutes
            DifficultyLevel.MODERATE: 2.0,  # 2 hours
            DifficultyLevel.HARD: 5.0,  # 5 hours
            DifficultyLevel.VERY_HARD: 10.0,  # 10 hours
            DifficultyLevel.EPIC: 20.0,  # 20 hours
        }
        return estimates.get(difficulty, 2.0)

    def update_status(
        self, item_id: str, status: Status, note: Optional[str] = None
    ) -> ActionItem:
        """Update status of an action item.

        Args:
            item_id: Item to update
            status: New status
            note: Optional note explaining status change

        Returns:
            Updated ActionItem
        """
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item = self.items[item_id]
        old_status = item.status
        item.status = status
        item.updated_at = datetime.now()

        # Set progress based on status
        if status == Status.COMPLETED:
            item.progress = 100
            item.completed_at = datetime.now()
        elif status.default_progress > item.progress:
            item.progress = status.default_progress

        if note:
            item.notes.append(
                {
                    "timestamp": datetime.now().isoformat(),
                    "type": "status_change",
                    "old_status": old_status.label,
                    "new_status": status.label,
                    "text": note,
                }
            )

        # Record progress checkpoint
        self._add_progress_checkpoint(
            item_id, item.progress, note or f"Status changed to {status.label}"
        )

        # If completed and has recurrence, create next occurrence
        if status == Status.COMPLETED and item.recurrence:
            self._create_recurring_item(item)

        self._save_items()
        logger.info(
            f"Updated item {item_id} status: {old_status.label} -> {status.label}"
        )
        return item

    def update_progress(
        self,
        item_id: str,
        progress: int,
        note: Optional[str] = None,
        metrics: Optional[Dict[str, Any]] = None,
        actual_hours: Optional[float] = None,
    ) -> ActionItem:
        """Update progress on an action item with detailed tracking.

        Args:
            item_id: Item to update
            progress: Progress percentage (0-100)
            note: Progress update note
            metrics: Optional metrics related to progress
            actual_hours: Actual hours spent on this update

        Returns:
            Updated ActionItem
        """
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item = self.items[item_id]
        old_progress = item.progress

        # Validate progress
        progress = max(0, min(100, progress))

        # Update item
        item.progress = progress
        item.updated_at = datetime.now()

        # Update status based on progress
        if progress >= 100:
            item.status = Status.COMPLETED
            item.completed_at = datetime.now()
        elif progress >= 90:
            item.status = Status.NEARLY_DONE
        elif progress > 0:
            item.status = Status.IN_PROGRESS
        else:
            item.status = Status.NOT_STARTED

        # Update actual hours
        if actual_hours is not None:
            item.actual_hours = (item.actual_hours or 0) + actual_hours

        if note:
            item.notes.append(
                {
                    "timestamp": datetime.now().isoformat(),
                    "type": "progress_update",
                    "old_progress": old_progress,
                    "new_progress": progress,
                    "text": note,
                }
            )

        # Record detailed progress checkpoint
        self._add_progress_checkpoint(
            item_id,
            progress,
            note or f"Progress update: {old_progress}% -> {progress}%",
            metrics,
        )

        self._save_items()
        logger.info(f"Updated item {item_id} progress: {old_progress}% -> {progress}%")
        return item

    def _add_progress_checkpoint(
        self,
        item_id: str,
        progress: int,
        note: str,
        metrics: Optional[Dict[str, Any]] = None,
    ):
        """Add a progress checkpoint to history."""
        checkpoint = ProgressCheckpoint(
            timestamp=datetime.now(), progress=progress, notes=note, metrics=metrics
        )
        self.progress_history[item_id].append(checkpoint)

    def add_note(
        self, item_id: str, note: str, note_type: str = "general"
    ) -> ActionItem:
        """Add a note to an action item.

        Args:
            item_id: Item to add note to
            note: Note text
            note_type: Type of note (general, insight, problem, solution)

        Returns:
            Updated ActionItem
        """
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item = self.items[item_id]
        item.notes.append(
            {"timestamp": datetime.now().isoformat(), "type": note_type, "text": note}
        )
        item.updated_at = datetime.now()

        self._save_items()
        return item

    def add_blocker(
        self, item_id: str, blocker: str, resolution_plan: Optional[str] = None
    ) -> ActionItem:
        """Add a blocker to an action item.

        Args:
            item_id: Item to block
            blocker: Description of what's blocking progress
            resolution_plan: Optional plan to resolve blocker

        Returns:
            Updated ActionItem
        """
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item = self.items[item_id]
        item.blockers.append(
            {
                "added_at": datetime.now().isoformat(),
                "blocker": blocker,
                "resolution_plan": resolution_plan,
                "resolved": False,
            }
        )
        item.status = Status.BLOCKED
        item.updated_at = datetime.now()

        self._save_items()
        return item

    def resolve_blocker(
        self, item_id: str, blocker_index: int, resolution_notes: str
    ) -> ActionItem:
        """Resolve a blocker.

        Args:
            item_id: Item with blocker
            blocker_index: Index of blocker in blockers list
            resolution_notes: Notes on how blocker was resolved

        Returns:
            Updated ActionItem
        """
        if item_id not in self.items:
            raise ValueError(f"Item {item_id} not found")

        item = self.items[item_id]
        if blocker_index < len(item.blockers):
            item.blockers[blocker_index]["resolved"] = True
            item.blockers[blocker_index]["resolved_at"] = datetime.now().isoformat()
            item.blockers[blocker_index]["resolution_notes"] = resolution_notes

        # If all blockers resolved, update status
        if all(b.get("resolved", False) for b in item.blockers):
            item.status = Status.IN_PROGRESS

        item.updated_at = datetime.now()
        self._save_items()
        return item

    def _create_recurring_item(self, original_item: ActionItem) -> Optional[ActionItem]:
        """Create next occurrence for a recurring item."""
        if not original_item.recurrence:
            return None

        recurrence = original_item.recurrence
        recurrence_type = recurrence.get("type", "weekly")
        interval = recurrence.get("interval", 1)

        # Calculate next deadline
        if original_item.deadline:
            next_deadline = original_item.deadline
        else:
            next_deadline = datetime.now()

        if recurrence_type == "daily":
            next_deadline = next_deadline + timedelta(days=interval)
        elif recurrence_type == "weekly":
            next_deadline = next_deadline + timedelta(weeks=interval)
        elif recurrence_type == "monthly":
            # Simple monthly calculation
            month = next_deadline.month + interval
            year = next_deadline.year + (month - 1) // 12
            month = (month - 1) % 12 + 1
            next_deadline = next_deadline.replace(year=year, month=month)
        else:
            return None

        # Create new item
        new_item = ActionItem(
            id=f"AI_{uuid.uuid4().hex[:8].upper()}",
            title=original_item.title,
            description=original_item.description,
            priority=original_item.priority,
            category=original_item.category,
            difficulty=original_item.difficulty,
            deadline=next_deadline,
            estimated_hours=original_item.estimated_hours,
            tags=original_item.tags.copy(),
            dependencies=original_item.dependencies.copy(),
            impact_score=original_item.impact_score,
            confidence_score=original_item.confidence_score,
            recurrence=original_item.recurrence,  # Keep recurrence
        )

        self.items[new_item.id] = new_item
        return new_item

    def get_item(self, item_id: str) -> Optional[ActionItem]:
        """Get item by ID."""
        return self.items.get(item_id)

    def get_items_by_status(self, status: Status) -> List[ActionItem]:
        """Get items filtered by status."""
        return [item for item in self.items.values() if item.status == status]

    def get_completed_items(self) -> List[ActionItem]:
        """Get all completed items."""
        return self.get_items_by_status(Status.COMPLETED)

    def get_in_progress_items(self) -> List[ActionItem]:
        """Get all in-progress items."""
        return [
            item
            for item in self.items.values()
            if item.status in [Status.IN_PROGRESS, Status.NEARLY_DONE, Status.BLOCKED]
        ]

    def get_pending_items(self) -> List[ActionItem]:
        """Get all pending/not started items."""
        return self.get_items_by_status(Status.NOT_STARTED)

    def get_overdue_items(self) -> List[ActionItem]:
        """Get overdue action items."""
        today = datetime.now()
        overdue = []

        for item in self.items.values():
            if (
                item.deadline
                and item.deadline < today
                and item.status
                not in [Status.COMPLETED, Status.CANCELLED, Status.DEFERRED]
            ):
                overdue.append(item)

        return sorted(overdue, key=lambda x: x.deadline)

    def get_upcoming_items(self, days: int = 7) -> List[ActionItem]:
        """Get action items due within specified days."""
        today = datetime.now()
        cutoff = today + timedelta(days=days)
        upcoming = []

        for item in self.items.values():
            if (
                item.deadline
                and item.deadline <= cutoff
                and item.deadline >= today
                and item.status not in [Status.COMPLETED, Status.CANCELLED]
            ):
                upcoming.append(item)

        return sorted(upcoming, key=lambda x: x.deadline)

    def get_critical_path(self) -> List[ActionItem]:
        """Get critical path items (high priority, high impact, near deadline)."""
        critical_items = []
        today = datetime.now()

        for item in self.items.values():
            if item.status in [Status.COMPLETED, Status.CANCELLED]:
                continue

            # Calculate criticality score
            score = 0

            # Priority weight (40%)
            priority_score = {
                PriorityLevel.CRITICAL: 40,
                PriorityLevel.HIGH: 30,
                PriorityLevel.MEDIUM: 20,
                PriorityLevel.LOW: 10,
                PriorityLevel.INFO: 5,
            }.get(item.priority, 20)

            # Impact weight (30%)
            impact_score = item.impact_score * 3  # 1-10 * 3

            # Urgency weight (30%) - based on days until deadline
            urgency_score = 0
            if item.deadline:
                days_until = (item.deadline - today).days
                if days_until <= 0:
                    urgency_score = 30  # Overdue
                elif days_until <= 3:
                    urgency_score = 25
                elif days_until <= 7:
                    urgency_score = 20
                elif days_until <= 14:
                    urgency_score = 15
                else:
                    urgency_score = 5

            total_score = priority_score + impact_score + urgency_score

            if total_score >= 60:  # Threshold for critical
                critical_items.append((item, total_score))

        # Sort by criticality score
        critical_items.sort(key=lambda x: x[1], reverse=True)
        return [item for item, _ in critical_items[:10]]  # Top 10 most critical

    def get_progress_history(self, item_id: str) -> List[ProgressCheckpoint]:
        """Get progress history for an item."""
        return self.progress_history.get(item_id, [])

    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive action item statistics."""
        if not self.items:
            return self._get_empty_stats()

        items_list = list(self.items.values())

        # Basic counts
        total = len(items_list)
        completed = len(self.get_completed_items())
        in_progress = len(self.get_in_progress_items())
        pending = len(self.get_pending_items())
        overdue = len(self.get_overdue_items())

        # Progress metrics
        avg_progress = (
            statistics.mean([item.progress for item in items_list]) if items_list else 0
        )
        median_progress = (
            statistics.median([item.progress for item in items_list])
            if items_list
            else 0
        )

        # Time metrics
        completed_items = self.get_completed_items()
        completion_times = []
        for item in completed_items:
            if item.created_at and item.completed_at:
                completion_time = (
                    item.completed_at - item.created_at
                ).total_seconds() / 3600  # hours
                completion_times.append(completion_time)

        avg_completion_hours = (
            statistics.mean(completion_times) if completion_times else 0
        )
        median_completion_hours = (
            statistics.median(completion_times) if completion_times else 0
        )

        # Accuracy metrics (estimated vs actual)
        estimation_accuracy = []
        for item in completed_items:
            if item.estimated_hours and item.actual_hours and item.estimated_hours > 0:
                accuracy = item.actual_hours / item.estimated_hours
                estimation_accuracy.append(accuracy)

        avg_estimation_accuracy = (
            statistics.mean(estimation_accuracy) if estimation_accuracy else 1.0
        )

        # Group by priority
        by_priority = defaultdict(
            lambda: {"total": 0, "completed": 0, "avg_progress": 0}
        )
        for item in items_list:
            priority_key = item.priority.label
            by_priority[priority_key]["total"] += 1
            if item.status == Status.COMPLETED:
                by_priority[priority_key]["completed"] += 1
            by_priority[priority_key]["avg_progress"] = (
                by_priority[priority_key].get("avg_progress", 0) + item.progress
            ) / by_priority[priority_key]["total"]

        # Group by category
        by_category = defaultdict(
            lambda: {"total": 0, "completed": 0, "avg_progress": 0}
        )
        for item in items_list:
            category_key = item.category.value
            by_category[category_key]["total"] += 1
            if item.status == Status.COMPLETED:
                by_category[category_key]["completed"] += 1
            by_category[category_key]["avg_progress"] = (
                by_category[category_key].get("avg_progress", 0) + item.progress
            ) / max(1, by_category[category_key]["total"])

        # Group by difficulty
        by_difficulty = defaultdict(
            lambda: {"total": 0, "completed": 0, "avg_completion_hours": 0}
        )
        for item in completed_items:
            difficulty_key = item.difficulty.label
            by_difficulty[difficulty_key]["total"] += 1
            by_difficulty[difficulty_key]["completed"] += 1
            if item.actual_hours:
                by_difficulty[difficulty_key]["avg_completion_hours"] = (
                    by_difficulty[difficulty_key].get("avg_completion_hours", 0)
                    + item.actual_hours
                ) / by_difficulty[difficulty_key]["total"]

        # Momentum metrics
        streak_stats = self.get_streak_stats()

        # Forecast completion
        forecast = self._forecast_completion()

        return {
            "summary": {
                "total_items": total,
                "completed_items": completed,
                "in_progress_items": in_progress,
                "pending_items": pending,
                "overdue_items": overdue,
                "completion_rate": (completed / total * 100) if total > 0 else 0,
                "avg_progress": avg_progress,
                "median_progress": median_progress,
                "avg_completion_hours": avg_completion_hours,
                "median_completion_hours": median_completion_hours,
                "estimation_accuracy": avg_estimation_accuracy,
                "productivity_score": self._calculate_productivity_score(
                    completed, total, avg_progress
                ),
            },
            "by_priority": dict(by_priority),
            "by_category": dict(by_category),
            "by_difficulty": dict(by_difficulty),
            "momentum": streak_stats,
            "forecast": forecast,
            "efficiency_metrics": self._calculate_efficiency_metrics(items_list),
        }

    def _get_empty_stats(self) -> Dict[str, Any]:
        """Return empty stats structure."""
        return {
            "summary": {
                "total_items": 0,
                "completed_items": 0,
                "in_progress_items": 0,
                "pending_items": 0,
                "overdue_items": 0,
                "completion_rate": 0,
                "avg_progress": 0,
                "median_progress": 0,
                "avg_completion_hours": 0,
                "median_completion_hours": 0,
                "estimation_accuracy": 0,
                "productivity_score": 0,
            },
            "by_priority": {},
            "by_category": {},
            "by_difficulty": {},
            "momentum": {"current_streak": 0, "longest_streak": 0},
            "forecast": {
                "predicted_completion_rate": 0,
                "estimated_days_to_complete": 0,
            },
            "efficiency_metrics": {},
        }

    def _calculate_productivity_score(
        self, completed: int, total: int, avg_progress: float
    ) -> float:
        """Calculate productivity score (0-100)."""
        if total == 0:
            return 0

        completion_score = (completed / total) * 60  # 60% weight
        progress_score = (avg_progress / 100) * 40  # 40% weight

        return completion_score + progress_score

    def _calculate_efficiency_metrics(self, items: List[ActionItem]) -> Dict[str, Any]:
        """Calculate efficiency metrics."""
        completed_items = [item for item in items if item.status == Status.COMPLETED]

        if not completed_items:
            return {}

        # Time efficiency
        time_efficiencies = []
        for item in completed_items:
            if item.estimated_hours and item.actual_hours and item.estimated_hours > 0:
                efficiency = (
                    item.estimated_hours / item.actual_hours
                    if item.actual_hours > 0
                    else 1.0
                )
                time_efficiencies.append(efficiency)

        avg_time_efficiency = (
            statistics.mean(time_efficiencies) if time_efficiencies else 1.0
        )

        # Priority adherence
        high_priority_completed = sum(
            1
            for item in completed_items
            if item.priority in [PriorityLevel.CRITICAL, PriorityLevel.HIGH]
        )
        total_high_priority = sum(
            1
            for item in items
            if item.priority in [PriorityLevel.CRITICAL, PriorityLevel.HIGH]
        )

        priority_adherence = (
            (high_priority_completed / total_high_priority * 100)
            if total_high_priority > 0
            else 100
        )

        # Deadline adherence
        deadline_met = 0
        deadline_items = [item for item in completed_items if item.deadline]
        for item in deadline_items:
            if item.completed_at and item.completed_at <= item.deadline:
                deadline_met += 1

        deadline_adherence = (
            (deadline_met / len(deadline_items) * 100) if deadline_items else 100
        )

        return {
            "avg_time_efficiency": avg_time_efficiency,
            "priority_adherence_pct": priority_adherence,
            "deadline_adherence_pct": deadline_adherence,
            "items_completed_per_week": self._calculate_weekly_completion_rate(),
            "avg_impact_score_completed": statistics.mean(
                [item.impact_score for item in completed_items]
            )
            if completed_items
            else 0,
        }

    def _calculate_weekly_completion_rate(self) -> float:
        """Calculate average items completed per week."""
        completed_items = self.get_completed_items()
        if not completed_items:
            return 0

        # Get completion dates
        completion_dates = []
        for item in completed_items:
            if item.completed_at:
                completion_dates.append(item.completed_at.date())

        if not completion_dates:
            return 0

        # Calculate weeks between first and last completion
        min_date = min(completion_dates)
        max_date = max(completion_dates)
        weeks = max(1, (max_date - min_date).days / 7)

        return len(completion_dates) / weeks

    def get_streak_stats(self) -> Dict[str, Any]:
        """Get completion streak statistics."""
        completed_items = self.get_completed_items()
        if not completed_items:
            return {"current_streak": 0, "longest_streak": 0, "streak_broken": False}

        # Sort by completion date
        completed_with_dates = [
            (item, item.completed_at.date())
            for item in completed_items
            if item.completed_at
        ]
        completed_with_dates.sort(key=lambda x: x[1])

        today = date.today()
        yesterday = today - timedelta(days=1)

        # Calculate streaks
        current_streak = 0
        longest_streak = 0
        temp_streak = 0
        prev_date = None

        for item, completion_date in reversed(completed_with_dates):
            if prev_date is None:
                # First item
                if completion_date in [today, yesterday]:
                    current_streak = 1
                temp_streak = 1
            else:
                # Check consecutive days
                if (prev_date - completion_date).days == 1:
                    temp_streak += 1
                    if completion_date in [today, yesterday]:
                        current_streak = temp_streak
                else:
                    temp_streak = 1

            longest_streak = max(longest_streak, temp_streak)
            prev_date = completion_date

        # Check if streak is broken
        last_completion = completed_with_dates[-1][1] if completed_with_dates else None
        streak_broken = (
            last_completion is not None
            and (today - last_completion).days > 1
            and current_streak > 0
        )

        return {
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_completion": last_completion.isoformat() if last_completion else None,
            "days_since_last": (today - last_completion).days
            if last_completion
            else None,
            "streak_broken": streak_broken,
            "streak_rank": self._get_streak_rank(current_streak),
        }

    def _get_streak_rank(self, streak: int) -> str:
        """Get streak rank/achievement level."""
        if streak >= 30:
            return "Legendary"
        elif streak >= 21:
            return "Master"
        elif streak >= 14:
            return "Advanced"
        elif streak >= 7:
            return "Intermediate"
        elif streak >= 3:
            return "Beginner"
        else:
            return "New"

    def _forecast_completion(self) -> Dict[str, Any]:
        """Forecast completion metrics."""
        pending_items = self.get_pending_items() + self.get_in_progress_items()
        if not pending_items:
            return {"predicted_completion_rate": 100, "estimated_days_to_complete": 0}

        # Calculate average completion rate from history
        completed_items = self.get_completed_items()
        if completed_items:
            avg_completion_days = []
            for item in completed_items:
                if item.created_at and item.completed_at:
                    days = (item.completed_at - item.created_at).days
                    avg_completion_days.append(max(1, days))

            avg_days = (
                statistics.mean(avg_completion_days) if avg_completion_days else 7
            )
        else:
            avg_days = 7  # Default

        # Calculate predicted completion
        total_pending = len(pending_items)
        avg_progress = (
            statistics.mean([item.progress for item in pending_items])
            if pending_items
            else 0
        )

        # Simple linear forecast
        completion_rate = (
            (avg_progress + ((100 - avg_progress) / avg_days * 7))
            if avg_days > 0
            else avg_progress
        )
        completion_rate = min(100, completion_rate)

        # Estimate days to complete all pending items
        if avg_progress > 0:
            days_to_complete = ((100 - avg_progress) / 100) * avg_days * total_pending
        else:
            days_to_complete = avg_days * total_pending

        return {
            "predicted_completion_rate": completion_rate,
            "estimated_days_to_complete": days_to_complete,
            "items_pending": total_pending,
            "avg_pending_progress": avg_progress,
            "confidence_level": "medium",  # Could be calculated based on variance
        }

    def get_insights(self) -> List[Dict[str, Any]]:
        """Generate insights from action item data."""
        insights = []
        stats = self.get_stats()

        # Insight 1: Completion rate
        completion_rate = stats["summary"]["completion_rate"]
        if completion_rate < 30:
            insights.append(
                {
                    "type": "warning",
                    "title": "Low Completion Rate",
                    "message": f"Only {completion_rate:.1f}% of action items completed. Consider breaking down larger items.",
                    "suggestion": "Focus on completing 1-2 small items to build momentum.",
                }
            )
        elif completion_rate > 80:
            insights.append(
                {
                    "type": "positive",
                    "title": "High Completion Rate",
                    "message": f"Great job! {completion_rate:.1f}% completion rate shows strong follow-through.",
                    "suggestion": "Consider taking on more challenging items or mentoring others.",
                }
            )

        # Insight 2: Overdue items
        overdue_count = stats["summary"]["overdue_items"]
        if overdue_count > 0:
            insights.append(
                {
                    "type": "critical",
                    "title": f"{overdue_count} Overdue Item(s)",
                    "message": f"You have {overdue_count} overdue action items.",
                    "suggestion": "Review overdue items and either complete, defer, or cancel them.",
                }
            )

        # Insight 3: Estimation accuracy
        accuracy = stats["summary"]["estimation_accuracy"]
        if accuracy < 0.7:
            insights.append(
                {
                    "type": "warning",
                    "title": "Optimistic Estimations",
                    "message": f"Tasks take {1 / accuracy:.1f}x longer than estimated on average.",
                    "suggestion": "Increase time estimates by 30-50% for similar future tasks.",
                }
            )
        elif accuracy > 1.3:
            insights.append(
                {
                    "type": "positive",
                    "title": "Conservative Estimations",
                    "message": "You're consistently completing tasks faster than estimated.",
                    "suggestion": "Consider slightly more aggressive timelines to increase throughput.",
                }
            )

        # Insight 4: Priority distribution
        by_priority = stats["by_priority"]
        high_priority_total = sum(
            v["total"] for k, v in by_priority.items() if k in ["CRITICAL", "HIGH"]
        )
        if high_priority_total > len(self.items) * 0.5:
            insights.append(
                {
                    "type": "warning",
                    "title": "Priority Inflation",
                    "message": "More than 50% of items are marked as high/critical priority.",
                    "suggestion": "Re-evaluate priorities and focus on truly critical items first.",
                }
            )

        # Insight 5: Streak status
        streak_stats = stats["momentum"]
        current_streak = streak_stats["current_streak"]
        if current_streak >= 7:
            insights.append(
                {
                    "type": "positive",
                    "title": f"{current_streak}-Day Completion Streak!",
                    "message": f"You've completed items for {current_streak} consecutive days.",
                    "suggestion": "Maintain this momentum with consistent daily progress.",
                }
            )
        elif streak_stats.get("streak_broken"):
            insights.append(
                {
                    "type": "warning",
                    "title": "Streak Broken",
                    "message": f"Your {streak_stats.get('current_streak', 0)}-day streak was broken.",
                    "suggestion": "Complete one item today to start a new streak.",
                }
            )

        return insights[:5]  # Return top 5 insights

    def export_report(self, format: str = "json") -> str:
        """Export comprehensive action item report.

        Args:
            format: Export format ('json', 'csv', 'text')

        Returns:
            Report in specified format
        """
        if format.lower() == "json":
            return json.dumps(self.get_stats(), indent=2, default=str)

        elif format.lower() == "text":
            return self._generate_text_report()

        elif format.lower() == "csv":
            return self._generate_csv_report()

        else:
            raise ValueError(f"Unsupported format: {format}")

    def _generate_text_report(self) -> str:
        """Generate human-readable text report."""
        stats = self.get_stats()
        insights = self.get_insights()

        lines = [
            "=" * 60,
            "ACTION ITEM TRACKER REPORT",
            "=" * 60,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"Total Items: {stats['summary']['total_items']}",
            f"Completion Rate: {stats['summary']['completion_rate']:.1f}%",
            f"Productivity Score: {stats['summary']['productivity_score']:.1f}/100",
            "",
            "SUMMARY",
            "-" * 40,
            f"Completed: {stats['summary']['completed_items']}",
            f"In Progress: {stats['summary']['in_progress_items']}",
            f"Pending: {stats['summary']['pending_items']}",
            f"Overdue: {stats['summary']['overdue_items']}",
            f"Average Progress: {stats['summary']['avg_progress']:.1f}%",
            "",
            "MOMENTUM",
            "-" * 40,
            f"Current Streak: {stats['momentum'].get('current_streak', 0)} days",
            f"Longest Streak: {stats['momentum'].get('longest_streak', 0)} days",
            f"Streak Rank: {stats['momentum'].get('streak_rank', 'New')}",
            "",
            "INSIGHTS",
            "-" * 40,
        ]

        for insight in insights[:3]:
            lines.append(f"[{insight['type'].upper()}] {insight['title']}")
            lines.append(f"  {insight['message']}")
            lines.append(f"  Suggestion: {insight['suggestion']}")
            lines.append("")

        lines.extend(
            [
                "CRITICAL PATH (Top 5)",
                "-" * 40,
            ]
        )

        critical_items = self.get_critical_path()[:5]
        for i, item in enumerate(critical_items, 1):
            lines.append(f"{i}. {item.title}")
            lines.append(
                f"   Priority: {item.priority.label} | Progress: {item.progress}%"
            )
            if item.deadline:
                days_left = (item.deadline - datetime.now()).days
                lines.append(
                    f"   Deadline: {item.deadline.strftime('%Y-%m-%d')} ({days_left} days)"
                )
            lines.append("")

        return "\n".join(lines)

    def _generate_csv_report(self) -> str:
        """Generate CSV report of all action items."""
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow(
            [
                "ID",
                "Title",
                "Priority",
                "Status",
                "Category",
                "Progress",
                "Created",
                "Deadline",
                "Completed",
                "Estimated Hours",
                "Actual Hours",
                "Impact Score",
                "Tags",
            ]
        )

        # Data rows
        for item in self.items.values():
            writer.writerow(
                [
                    item.id,
                    item.title,
                    item.priority.label,
                    item.status.label,
                    item.category.value,
                    item.progress,
                    item.created_at.strftime("%Y-%m-%d"),
                    item.deadline.strftime("%Y-%m-%d") if item.deadline else "",
                    item.completed_at.strftime("%Y-%m-%d") if item.completed_at else "",
                    item.estimated_hours or "",
                    item.actual_hours or "",
                    item.impact_score,
                    ";".join(item.tags),
                ]
            )

        return output.getvalue()

    def clear_completed(self, older_than_days: int = 30) -> int:
        """Remove completed items older than specified days.

        Args:
            older_than_days: Remove items completed more than this many days ago

        Returns:
            Number of items removed
        """
        cutoff_date = datetime.now() - timedelta(days=older_than_days)
        items_to_remove = []

        for item_id, item in self.items.items():
            if (
                item.status == Status.COMPLETED
                and item.completed_at
                and item.completed_at < cutoff_date
            ):
                items_to_remove.append(item_id)

        for item_id in items_to_remove:
            del self.items[item_id]
            if item_id in self.progress_history:
                del self.progress_history[item_id]

        if items_to_remove:
            self._save_items()

        return len(items_to_remove)

    def reset(self, confirm: bool = False) -> bool:
        """Reset all action items (use with caution).

        Args:
            confirm: Must be True to proceed

        Returns:
            True if reset, False otherwise
        """
        if not confirm:
            logger.warning("Reset not confirmed. Set confirm=True to reset.")
            return False

        self.items.clear()
        self.progress_history.clear()
        self._save_items()
        logger.info("Action item tracker has been reset.")
        return True


# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)

    # Create tracker
    tracker = ActionItemTracker("my_action_items.json")

    # Add some sample items
    print("Adding sample action items...")

    # From recommendation
    sample_recommendation = {
        "area": "Risk Management",
        "finding": "Position sizes exceed 5% of account",
        "advice": "Reduce position sizes to max 2% per trade",
        "priority": "HIGH",
        "expected_impact": "HIGH",
        "reason": "Current sizing exposes account to excessive risk",
    }

    item1 = tracker.add_item_from_recommendation(sample_recommendation)
    print(f"Added item: {item1.title}")

    # Manual item
    item2 = tracker.add_item(
        title="Review last 10 losing trades",
        description="Analyze patterns in losing trades to identify systematic issues",
        priority=PriorityLevel.MEDIUM,
        category=Category.REVIEW,
        difficulty=DifficultyLevel.MODERATE,
        deadline=datetime.now() + timedelta(days=7),
        tags=["review", "analysis", "improvement"],
    )
    print(f"Added item: {item2.title}")

    # Update progress
    tracker.update_progress(item1.id, 50, "Reduced position sizes in 5 trades")

    # Get stats
    stats = tracker.get_stats()
    print(f"\nCompletion Rate: {stats['summary']['completion_rate']:.1f}%")

    # Get insights
    insights = tracker.get_insights()
    print(f"\nInsights: {len(insights)} generated")

    # Export report
    report = tracker.export_report(format="text")
    print(f"\n{report[:500]}...")  # Print first 500 chars
