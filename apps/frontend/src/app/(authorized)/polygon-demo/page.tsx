"use client";

import React, { useState } from "react";
import { Button } from "@heroui/react";

import { PolygonEditor } from "@/components/common/polygon-editor";
import { RoomPolygonDrawModal } from "@/components/modals/RoomPolygonDrawModal";

/**
 * Demo page for testing polygon drawing functionality with rooms
 * This page demonstrates how to use the PolygonEditor component
 */
export default function PolygonDemoPage() {
  const [points, setPoints] = useState<number[]>([
    100, 100, 300, 100, 250, 250,
  ]); // Example initial polygon
  const [isModalOpen, setIsModalOpen] = useState(false);

  // Example image - you can replace with your actual diagram image
  const demoImageSrc =
    "https://via.placeholder.com/800x600/e8f5e9/4caf50?text=Floor+Plan+Diagram";
  const imageWidth = 800;
  const imageHeight = 600;

  const handlePointsChange = (newPoints: number[]) => {
    setPoints(newPoints);
    console.log("Points updated:", newPoints);
  };

  const handleSaveFromModal = async (newPoints: number[]) => {
    console.log("Saving points from modal:", newPoints);
    setPoints(newPoints);
    // Here you would typically send the points to your API
    // Example:
    // await diagramRoomApi.updateRoom(roomId, { points_pt: newPoints });
  };

  const handleResetPoints = () => {
    setPoints([]);
  };

  const handleLoadSamplePolygon = () => {
    setPoints([150, 150, 600, 150, 650, 400, 200, 450]);
  };

  return (
    <div className="p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Polygon Drawing Demo
          </h1>
          <p className="text-gray-600">
            Test the room polygon drawing functionality
          </p>
        </div>

        {/* Basic Editor */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-xl font-semibold mb-4">
            Basic Polygon Editor (Inline)
          </h2>
          <PolygonEditor
            editable={true}
            fillColor="rgba(16, 185, 129, 0.3)"
            imageHeight={imageHeight}
            imageSrc={demoImageSrc}
            imageWidth={imageWidth}
            initialPoints={points}
            strokeColor="#10b981"
            onPointsChange={handlePointsChange}
          />

          <div className="mt-6 space-y-4">
            <div className="flex gap-2">
              <Button color="primary" onPress={() => setIsModalOpen(true)}>
                Open Modal Editor
              </Button>
              <Button color="secondary" onPress={handleLoadSamplePolygon}>
                Load Sample Polygon
              </Button>
              <Button
                color="danger"
                variant="light"
                onPress={handleResetPoints}
              >
                Reset Points
              </Button>
            </div>

            <div className="bg-gray-50 p-4 rounded">
              <h3 className="font-semibold mb-2">Current Points Array:</h3>
              <pre className="text-xs overflow-x-auto">
                {JSON.stringify(points, null, 2)}
              </pre>
              <p className="text-sm text-gray-600 mt-2">
                This array is in the format [x1, y1, x2, y2, x3, y3, ...] which
                matches the <code>points_pt</code> field in the backend API.
              </p>
            </div>
          </div>
        </div>

        {/* Modal Editor */}
        <RoomPolygonDrawModal
          imageHeight={imageHeight}
          imageSrc={demoImageSrc}
          imageWidth={imageWidth}
          initialPoints={points}
          isOpen={isModalOpen}
          mode="edit"
          roomName="Sample Room"
          onClose={() => setIsModalOpen(false)}
          onSave={handleSaveFromModal}
        />

        {/* Instructions */}
        <div className="bg-blue-50 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4 text-blue-900">
            How to Use
          </h2>
          <div className="space-y-2 text-blue-800">
            <h3 className="font-semibold mt-4">Drawing Mode (0-2 points):</h3>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li>Click anywhere on the image to add points</li>
              <li>You need at least 3 points to create a polygon</li>
            </ul>

            <h3 className="font-semibold mt-4">Editing Mode (3+ points):</h3>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li>Drag the red control points to move them</li>
              <li>Click on the polygon edge to insert a new point</li>
              <li>
                Double-click any control point to remove it (min 3 points)
              </li>
            </ul>

            <h3 className="font-semibold mt-4">Integration with Backend:</h3>
            <ul className="list-disc list-inside space-y-1 ml-4">
              <li>
                The points array format matches the <code>points_pt</code> field
                in DiagramRoom models
              </li>
              <li>
                Points are stored as pixel coordinates: [x1, y1, x2, y2, ...]
              </li>
              <li>
                Use <code>diagramRelationService.updateRoomPolygon()</code> to
                save to backend
              </li>
            </ul>
          </div>
        </div>

        {/* Sample Integration Code */}
        <div className="bg-gray-50 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-900">
            Sample Integration Code
          </h2>
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold mb-2 text-sm text-gray-700">
                1. Add to Room Table
              </h3>
              <pre className="bg-white p-4 rounded border text-xs overflow-x-auto">
                {`// In your room table component
const [isPolygonModalOpen, setIsPolygonModalOpen] = useState(false);
const [selectedRoom, setSelectedRoom] = useState(null);

// Add button in table actions column
<Button 
  size="sm" 
  onClick={() => {
    setSelectedRoom(room);
    setIsPolygonModalOpen(true);
  }}
>
  {room.pointsPt?.length > 0 ? "Edit" : "Draw"} Polygon
</Button>

// Add modal at bottom of component
<RoomPolygonDrawModal
  isOpen={isPolygonModalOpen}
  onClose={() => setIsPolygonModalOpen(false)}
  onSave={async (points) => {
    await diagramRelationService.updateRoomPolygon(
      selectedRoom.relationId,
      points
    );
    await refreshRoomData(); // Refresh your table
  }}
  imageSrc={diagramImageUrl}
  imageWidth={imageSize.width}
  imageHeight={imageSize.height}
  initialPoints={selectedRoom?.pointsPt || []}
  roomName={selectedRoom?.name}
  mode={selectedRoom?.pointsPt?.length > 0 ? "edit" : "create"}
/>`}
              </pre>
            </div>

            <div>
              <h3 className="font-semibold mb-2 text-sm text-gray-700">
                2. Display Polygon Thumbnail in Table
              </h3>
              <pre className="bg-white p-4 rounded border text-xs overflow-x-auto">
                {`import { RoomPolygonViewer } from "@/components/common/room-polygon-viewer";

// In table cell
{room.pointsPt?.length > 0 ? (
  <RoomPolygonViewer
    imageWidth={800}
    imageHeight={600}
    points={room.pointsPt}
    maxWidth={100}
  />
) : (
  <span className="text-gray-400">No polygon</span>
)}`}
              </pre>
            </div>

            <div>
              <h3 className="font-semibold mb-2 text-sm text-gray-700">
                3. Update Backend API
              </h3>
              <pre className="bg-white p-4 rounded border text-xs overflow-x-auto">
                {`import { diagramRelationService } from "@/lib/services/drawing-relation-service";

// Update polygon only
await diagramRelationService.updateRoomPolygon(
  relationId, 
  [100, 100, 300, 100, 250, 250]
);

// Or update with bbox
await diagramRelationService.updateDiagramRoom(
  relationId,
  { topleft: { x: 0.1, y: 0.1 }, bottomright: { x: 0.3, y: 0.3 } },
  [100, 100, 300, 100, 250, 250]
);`}
              </pre>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
