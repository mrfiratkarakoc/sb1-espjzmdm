/*
  # Fix RLS Policies for uploaded_files Table

  1. Security Issues Fixed
    - Remove "Anyone can insert uploaded files" policy that allows unrestricted access
    - Add restrictive authenticated-only INSERT policy
    - Ensure RLS policies follow principle of least privilege
    - Only authenticated users can upload files
    - Anyone can view files (public read access)

  2. Changes
    - Drop overly permissive INSERT policy
    - Create new INSERT policy requiring authentication
*/

DROP POLICY IF EXISTS "Anyone can insert uploaded files" ON uploaded_files;

CREATE POLICY "Authenticated users can insert uploaded files"
  ON uploaded_files
  FOR INSERT
  TO authenticated
  WITH CHECK (true);
