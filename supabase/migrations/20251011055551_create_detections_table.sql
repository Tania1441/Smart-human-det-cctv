/*
  # Smart CCTV Detection System Schema

  1. New Tables
    - `detections`
      - `id` (uuid, primary key) - Unique identifier for each detection
      - `timestamp` (timestamptz) - When the detection occurred
      - `object_type` (text) - Type of object detected (e.g., 'human', 'person')
      - `confidence` (float) - Detection confidence score (0-1)
      - `latitude` (float) - GPS latitude coordinate
      - `longitude` (float) - GPS longitude coordinate
      - `created_at` (timestamptz) - Record creation timestamp

  2. Security
    - Enable RLS on `detections` table
    - Add policy for authenticated users to read all detections
    - Add policy for service role to insert detections
    - Public read access for demo purposes (can be restricted later)

  3. Indexes
    - Index on timestamp for efficient time-based queries
    - Index on object_type for filtering by detection type
*/

-- Create detections table
CREATE TABLE IF NOT EXISTS detections (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  timestamp timestamptz NOT NULL DEFAULT now(),
  object_type text NOT NULL DEFAULT 'person',
  confidence float NOT NULL DEFAULT 0.0,
  latitude float,
  longitude float,
  created_at timestamptz DEFAULT now()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_detections_timestamp ON detections(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_detections_object_type ON detections(object_type);

-- Enable Row Level Security
ALTER TABLE detections ENABLE ROW LEVEL SECURITY;

-- Allow public read access for demonstration (adjust as needed for production)
CREATE POLICY "Allow public read access to detections"
  ON detections
  FOR SELECT
  TO anon
  USING (true);

-- Allow authenticated users to read all detections
CREATE POLICY "Authenticated users can read all detections"
  ON detections
  FOR SELECT
  TO authenticated
  USING (true);

-- Allow service role and authenticated users to insert detections
CREATE POLICY "Service role can insert detections"
  ON detections
  FOR INSERT
  TO authenticated
  WITH CHECK (true);

-- Allow anon to insert for backend service
CREATE POLICY "Allow backend service to insert detections"
  ON detections
  FOR INSERT
  TO anon
  WITH CHECK (true);