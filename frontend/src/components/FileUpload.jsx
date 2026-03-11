import React, { useRef, useState, useEffect, useCallback } from "react";
import "./FileUpload.css";

export default function FileUpload({ onUpload }) {
  const inputRef = useRef();
  const [dragging, setDragging] = useState(false);

  const handleFile = useCallback(
    (file) => {
      if (file && file.name.toLowerCase().endsWith(".csv")) {
        onUpload(file);
      }
    },
    [onUpload]
  );

  /* Global drag-and-drop */
  useEffect(() => {
    const onDragOver = (e) => {
      e.preventDefault();
      setDragging(true);
    };
    const onDragLeave = (e) => {
      e.preventDefault();
      if (e.relatedTarget === null) setDragging(false);
    };
    const onDrop = (e) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer?.files?.[0];
      handleFile(file);
    };
    window.addEventListener("dragover", onDragOver);
    window.addEventListener("dragleave", onDragLeave);
    window.addEventListener("drop", onDrop);
    return () => {
      window.removeEventListener("dragover", onDragOver);
      window.removeEventListener("dragleave", onDragLeave);
      window.removeEventListener("drop", onDrop);
    };
  }, [handleFile]);

  return (
    <>
      <button className="upload-btn" onClick={() => inputRef.current?.click()}>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>
        Upload CSV
        <input
          ref={inputRef}
          type="file"
          accept=".csv"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
      </button>

      {dragging && (
        <div className="drop-overlay">
          <div className="drop-zone">📂 Drop your CSV file here</div>
        </div>
      )}
    </>
  );
}
