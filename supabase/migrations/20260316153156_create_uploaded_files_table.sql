/*
  # Create uploaded files table

  1. New Tables
    - `uploaded_files`
      - `id` (uuid, primary key)
      - `stored_name` (text, unique) - Disk'te kaydedilen dosya adı
      - `original_name` (text) - Orijinal dosya adı
      - `uploaded_at` (timestamp) - Yükleme tarihi
      - `created_at` (timestamp) - Oluşturma tarihi

  2. Security
    - Enable RLS on `uploaded_files` table
    - Add policy for public read access (dosyaları her kullanıcı görebilir)
    - Add policy for public insert (dosya yükleme için)
*/

CREATE TABLE IF NOT EXISTS uploaded_files (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  stored_name text UNIQUE NOT NULL,
  original_name text NOT NULL,
  uploaded_at timestamptz NOT NULL,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE uploaded_files ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Anyone can read uploaded files"
  ON uploaded_files
  FOR SELECT
  TO anon, authenticated
  USING (true);

CREATE POLICY "Anyone can insert uploaded files"
  ON uploaded_files
  FOR INSERT
  TO anon, authenticated
  WITH CHECK (true);
