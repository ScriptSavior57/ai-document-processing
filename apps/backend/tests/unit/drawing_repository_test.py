import uuid
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from app.db.models.drawing import Drawing
from app.domain.models.drawing_models import DomainDrawingCreateModel, DomainDrawingUpdateModel
from app.infrastructure.repositories.drawing_repository_impl import DrawingRepositoryImpl


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    session = MagicMock(spec=Session)
    session.query.return_value = session
    session.filter.return_value = session
    session.first.return_value = None
    return session


@pytest.fixture
def drawing_repository(mock_db_session):
    """Create a drawing repository instance with a mock session."""
    return DrawingRepositoryImpl(mock_db_session)


def test_create_drawing(drawing_repository, mock_db_session):
    """Test creating a drawing."""
    # Arrange
    test_id = str(uuid.uuid4())
    # Mock uuid4 to return a fixed ID
    with patch('uuid.uuid4', return_value=uuid.UUID(test_id)):
        # Create a domain model for the test
        drawing_data = DomainDrawingCreateModel(
            name="Test Drawing",
            file_id="test-file-id",
            project_id="test-project-id"
        )
        
        # Create a mock Drawing instance that would be returned
        mock_drawing = Drawing(
            id=test_id,
            name="Test Drawing",
            file_id="test-file-id",
            project_id="test-project-id",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            deleted_at=None
        )
        
        # Setup mock return values
        mock_db_session.add.return_value = None
        mock_db_session.commit.return_value = None
        mock_db_session.refresh.side_effect = lambda x: None
        
        # After refreshing, the Drawing should be available for _to_domain_model
        drawing_repository._to_domain_model = MagicMock(return_value=mock_drawing)
        
        # Act
        result = drawing_repository.create(drawing_data)
        
        # Assert
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
        assert result == mock_drawing
        

def test_get_by_id(drawing_repository, mock_db_session):
    """Test getting a drawing by ID."""
    # Arrange
    test_id = str(uuid.uuid4())
    mock_drawing = Drawing(
        id=test_id,
        name="Test Drawing",
        file_id="test-file-id",
        project_id="test-project-id",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        deleted_at=None
    )
    
    # Setup mock query to return the drawing
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_drawing
    
    # Mock the domain model conversion
    expected_domain_model = MagicMock()
    drawing_repository._to_domain_model = MagicMock(return_value=expected_domain_model)
    
    # Act
    result = drawing_repository.get_by_id(test_id)
    
    # Assert
    assert result == expected_domain_model
    drawing_repository._to_domain_model.assert_called_once_with(mock_drawing, False)


def test_update_drawing(drawing_repository, mock_db_session):
    """Test updating a drawing."""
    # Arrange
    test_id = str(uuid.uuid4())
    mock_drawing = Drawing(
        id=test_id,
        name="Old Name",
        file_id="old-file-id",
        project_id="old-project-id",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        deleted_at=None
    )
    
    # Setup mock query to return the drawing
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_drawing
    
    # Create update data
    update_data = DomainDrawingUpdateModel(
        id=test_id,
        name="New Name",
        file_id="new-file-id",
        project_id="new-project-id"
    )
    
    # Mock the domain model conversion
    expected_domain_model = MagicMock()
    drawing_repository._to_domain_model = MagicMock(return_value=expected_domain_model)
    
    # Act
    result = drawing_repository.update(test_id, update_data)
    
    # Assert
    assert mock_drawing.name == "New Name"
    assert mock_drawing.file_id == "new-file-id"
    assert mock_drawing.project_id == "new-project-id"
    mock_db_session.commit.assert_called_once()
    assert result == expected_domain_model


def test_delete_drawing(drawing_repository, mock_db_session):
    """Test deleting a drawing."""
    # Arrange
    test_id = str(uuid.uuid4())
    mock_drawing = Drawing(
        id=test_id,
        name="Test Drawing",
        file_id="test-file-id",
        project_id="test-project-id",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        deleted_at=None
    )
    
    # Setup mock query to return the drawing
    mock_db_session.query.return_value.filter.return_value.first.return_value = mock_drawing
    
    # Act
    result = drawing_repository.delete(test_id)
    
    # Assert
    assert result is True
    assert mock_drawing.deleted_at is not None
    mock_db_session.commit.assert_called_once()


def test_delete_nonexistent_drawing(drawing_repository, mock_db_session):
    """Test deleting a drawing that doesn't exist."""
    # Arrange
    test_id = str(uuid.uuid4())
    
    # Setup mock query to return None (drawing not found)
    mock_db_session.query.return_value.filter.return_value.first.return_value = None
    
    # Act
    result = drawing_repository.delete(test_id)
    
    # Assert
    assert result is False
    mock_db_session.commit.assert_not_called()


def test_get_all_drawings(drawing_repository, mock_db_session):
    """Test getting all drawings with pagination."""
    # Arrange
    # Create some mock drawings
    mock_drawings = [
        Drawing(
            id=str(uuid.uuid4()),
            name=f"Drawing {i}",
            file_id=f"file-{i}",
            project_id="test-project",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            deleted_at=None
        )
        for i in range(3)
    ]
    
    # Setup mock for the query
    mock_query = mock_db_session.query.return_value
    mock_query.filter.return_value = mock_query
    mock_query.filter.return_value.count.return_value = 3
    mock_query.order_by.return_value = mock_query
    mock_query.offset.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.all.return_value = mock_drawings
    
    # Mock the domain model conversion
    domain_models = [MagicMock() for _ in range(3)]
    drawing_repository._to_domain_model = MagicMock(side_effect=domain_models)
    
    # Act
    results, total = drawing_repository.get_all(project_id="test-project", limit=10, offset=0)
    
    # Assert
    assert len(results) == 3
    assert total == 3
    assert results == domain_models
    assert drawing_repository._to_domain_model.call_count == 3 