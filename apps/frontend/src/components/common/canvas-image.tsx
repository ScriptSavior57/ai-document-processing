"use client";

import React, { useRef, useEffect, useCallback } from "react";

interface CanvasImageProps {
  src: string;
  alt: string;
  width: number;
  height: number;
  className?: string;
  style?: React.CSSProperties;
  onLoad?: (event: React.SyntheticEvent<HTMLImageElement>) => void;
}

export const CanvasImage: React.FC<CanvasImageProps> = ({
  src,
  alt,
  width,
  height,
  className = "",
  style = {},
  onLoad,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const imageRef = useRef<HTMLImageElement | null>(null);

  const drawImage = useCallback(() => {
    const canvas = canvasRef.current;

    if (!canvas || !imageRef.current) return;

    const ctx = canvas.getContext("2d");

    if (!ctx) return;

    // Clear canvas before drawing
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw the image on the canvas
    ctx.drawImage(imageRef.current, 0, 0, canvas.width, canvas.height);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;

    if (!canvas || !src) return;

    // Create a new image equipment to load the image
    const img = new Image();

    img.crossOrigin = "anonymous"; // Enable CORS if needed
    imageRef.current = img;

    img.onload = (event) => {
      drawImage();

      // Call the onLoad callback if provided
      if (onLoad) {
        // Create a more complete synthetic event object
        const syntheticEvent = {
          currentTarget: img,
          target: img,
          nativeEvent: event as Event,
          bubbles: false,
          cancelable: false,
          defaultPrevented: false,
          eventPhase: 0,
          isTrusted: true,
          preventDefault: () => {},
          isDefaultPrevented: () => false,
          stopPropagation: () => {},
          isPropagationStopped: () => false,
          persist: () => {},
          timeStamp: Date.now(),
          type: "load",
        } as React.SyntheticEvent<HTMLImageElement>;

        onLoad(syntheticEvent);
      }
    };

    img.onerror = (error) => {
      console.error("Failed to load image:", error);
    };

    // Start loading the image
    img.src = src;

    // Cleanup function
    return () => {
      if (imageRef.current) {
        imageRef.current.onload = null;
        imageRef.current.onerror = null;
      }
    };
  }, [src, drawImage, onLoad]);

  // Redraw when dimensions change
  useEffect(() => {
    if (imageRef.current?.complete) {
      drawImage();
    }
  }, [width, height, drawImage]);

  return (
    <canvas
      ref={canvasRef}
      aria-label={alt}
      className={className}
      height={height}
      role="img"
      style={style}
      width={width}
    />
  );
};
