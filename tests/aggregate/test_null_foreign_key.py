import pytest
import sqlalchemy as sa

from sqlalchemy_utils.aggregates import aggregated


@pytest.fixture
def models(Base):
    class UserList(Base):
        __tablename__ = 'user_list'
        id = sa.Column(sa.Integer, primary_key=True)

        @aggregated(
            'events',
            sa.Column(sa.Boolean, default=False, nullable=False),
        )
        def has_event(self):
            return sa.func.count(Event.id) > 0

        events = sa.orm.relationship('Event', backref='user_list')

    class Event(Base):
        __tablename__ = 'event'
        id = sa.Column(sa.Integer, primary_key=True)
        user_list_id = sa.Column(sa.Integer, sa.ForeignKey('user_list.id'))

    return UserList, Event


@pytest.fixture
def init_models(models):
    pass


class TestAggregateWhenForeignKeyIsCleared:
    def test_flush_sets_boolean_aggregate_back_to_false(
        self, session, models
    ):
        UserList, Event = models
        user_list = UserList()
        event = Event(user_list=user_list)
        session.add_all([user_list, event])
        session.flush()
        session.refresh(user_list)
        assert user_list.has_event is True

        event.user_list_id = None
        session.flush()
        session.refresh(user_list)
        assert user_list.has_event is False

    def test_expired_foreign_key_still_updates_previous_parent(
        self, session, models
    ):
        UserList, Event = models
        user_list = UserList()
        event = Event(user_list=user_list)
        session.add_all([user_list, event])
        session.commit()
        session.refresh(user_list)
        assert user_list.has_event is True

        event.user_list_id = None
        session.commit()
        session.refresh(user_list)
        assert user_list.has_event is False

    def test_moving_foreign_key_updates_both_parents(self, session, models):
        UserList, Event = models
        first = UserList()
        second = UserList()
        event = Event(user_list=first)
        session.add_all([first, second, event])
        session.commit()
        session.refresh(first)
        assert first.has_event is True

        event.user_list_id = second.id
        session.commit()
        session.refresh(first)
        session.refresh(second)
        assert first.has_event is False
        assert second.has_event is True

    def test_clearing_relationship_updates_previous_parent(
        self, session, models
    ):
        UserList, Event = models
        user_list = UserList()
        event = Event(user_list=user_list)
        session.add_all([user_list, event])
        session.commit()
        session.refresh(user_list)
        assert user_list.has_event is True

        event.user_list = None
        session.commit()
        session.refresh(user_list)
        assert user_list.has_event is False
