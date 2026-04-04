// src/pages/Analyze.tsx
import { useState, useRef } from "react";
import type { DragEvent } from "react";
import { uploadCV, analyzeCV, deleteCV } from "../api/client";
import { useAuth } from "../context/AuthContext";
import styles from "./Analyze.module.css";

interface AnalysisResult {
  suitability_score: number;
  suitability_verdict: string;
  matched_skills: string[];
  missing_skills: string[];
  skills_to_add: string[];
  summary: string;
}

export default function Analyze() {
  const { user, logout } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [jd, setJd] = useState("");
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [cvUploaded, setCvUploaded] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const handleFile = (f: File) => {
    const ext = f.name.split(".").pop()?.toLowerCase();
    if (!["pdf", "docx"].includes(ext || "")) {
      setError("Only PDF and DOCX files are supported");
      return;
    }
    setFile(f);
    setError("");
  };

  const handleDrop = (e: DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      await uploadCV(file);
      setCvUploaded(true);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleAnalyze = async () => {
    if (!jd.trim()) {
      setError("Please enter a job description");
      return;
    }
    setAnalyzing(true);
    setError("");
    setResult(null);
    try {
      const res = await analyzeCV(jd);
      setResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleReset = async () => {
    try {
      await deleteCV();
    } catch {}
    setFile(null);
    setCvUploaded(false);
    setResult(null);
    setJd("");
    setError("");
  };

  const scoreColor = (score: number) =>
    score >= 75
      ? "var(--success)"
      : score >= 50
        ? "var(--warning)"
        : "var(--danger)";

  return (
    <div className={styles.page}>
      {/* Header */}
      <header className={styles.header}>
        <div className={styles.logo}>
          <span className={styles.logoMark}>cv</span>
          <span className={styles.logoText}>match</span>
        </div>
        <div className={styles.userInfo}>
          <span className={styles.userName}>{user?.full_name}</span>
          <button className={styles.logoutBtn} onClick={logout}>
            Sign out
          </button>
        </div>
      </header>

      <main className={styles.main}>
        {/* Hero text */}
        <div className={styles.hero}>
          <h1 className={styles.heroTitle}>
            Match your CV to
            <br />
            <span className={styles.heroAccent}>any job description</span>
          </h1>
          <p className={styles.heroSub}>
            AI-powered analysis that tells you exactly where you stand
          </p>
        </div>

        <div className={styles.grid}>
          {/* Left column — inputs */}
          <div className={styles.inputCol}>
            {/* CV Upload */}
            <div className={styles.section}>
              <div className={styles.sectionHeader}>
                <span className={styles.sectionNum}>01</span>
                <h2 className={styles.sectionTitle}>Upload your CV</h2>
              </div>

              {!cvUploaded ? (
                <>
                  <div
                    className={`${styles.dropzone} ${dragging ? styles.dragging : ""} ${file ? styles.hasFile : ""}`}
                    onDragOver={(e) => {
                      e.preventDefault();
                      setDragging(true);
                    }}
                    onDragLeave={() => setDragging(false)}
                    onDrop={handleDrop}
                    onClick={() => fileRef.current?.click()}
                  >
                    <input
                      ref={fileRef}
                      type="file"
                      accept=".pdf,.docx"
                      style={{ display: "none" }}
                      onChange={(e) =>
                        e.target.files?.[0] && handleFile(e.target.files[0])
                      }
                    />
                    {file ? (
                      <div className={styles.fileInfo}>
                        <span className={styles.fileIcon}>📄</span>
                        <span className={styles.fileName}>{file.name}</span>
                        <span className={styles.fileSize}>
                          {(file.size / 1024).toFixed(0)} KB
                        </span>
                      </div>
                    ) : (
                      <div className={styles.dropText}>
                        <span className={styles.dropIcon}>↑</span>
                        <span>Drop your CV here or click to browse</span>
                        <span className={styles.dropHint}>PDF or DOCX</span>
                      </div>
                    )}
                  </div>

                  <button
                    className={styles.btn}
                    onClick={handleUpload}
                    disabled={!file || uploading}
                  >
                    {uploading ? (
                      <span className={styles.spinner} />
                    ) : (
                      "Upload CV"
                    )}
                  </button>
                </>
              ) : (
                <div className={styles.uploadedState}>
                  <span className={styles.checkmark}>✓</span>
                  <span>CV uploaded successfully</span>
                  <button className={styles.resetBtn} onClick={handleReset}>
                    Replace
                  </button>
                </div>
              )}
            </div>

            {/* JD Input */}
            <div className={styles.section}>
              <div className={styles.sectionHeader}>
                <span className={styles.sectionNum}>02</span>
                <h2 className={styles.sectionTitle}>Paste job description</h2>
              </div>
              <textarea
                className={styles.textarea}
                placeholder="Paste the full job description here..."
                value={jd}
                onChange={(e) => setJd(e.target.value)}
                rows={10}
              />
              <div className={styles.jdMeta}>
                <span className={styles.charCount}>{jd.length} characters</span>
              </div>
            </div>

            {error && <p className={styles.error}>{error}</p>}

            <button
              className={`${styles.btn} ${styles.btnPrimary}`}
              onClick={handleAnalyze}
              disabled={analyzing || !cvUploaded}
            >
              {analyzing ? (
                <>
                  <span className={styles.spinner} />
                  Analyzing...
                </>
              ) : (
                "Analyze match →"
              )}
            </button>

            {!cvUploaded && (
              <p className={styles.hint}>
                Upload your CV first to enable analysis
              </p>
            )}
          </div>

          {/* Right column — results */}
          <div className={styles.resultCol}>
            {!result && !analyzing && (
              <div className={styles.emptyState}>
                <div className={styles.emptyIcon}>◎</div>
                <p>Your analysis results will appear here</p>
              </div>
            )}

            {analyzing && (
              <div className={styles.loadingState}>
                <div className={styles.loadingRing} />
                <p>Analyzing your CV against the job description...</p>
                <span className={styles.loadingHint}>
                  This takes about 10-15 seconds
                </span>
              </div>
            )}

            {result && (
              <div className={styles.results}>
                {/* Score */}
                <div className={styles.scoreCard}>
                  <div className={styles.scoreLeft}>
                    <span className={styles.scoreLabel}>Match score</span>
                    <span
                      className={styles.scoreValue}
                      style={{ color: scoreColor(result.suitability_score) }}
                    >
                      {result.suitability_score}
                      <span className={styles.scoreMax}>/100</span>
                    </span>
                    <span className={styles.verdict}>
                      {result.suitability_verdict}
                    </span>
                  </div>
                  <div className={styles.scoreRight}>
                    <svg viewBox="0 0 100 100" className={styles.scoreRing}>
                      <circle
                        cx="50"
                        cy="50"
                        r="40"
                        className={styles.ringBg}
                      />
                      <circle
                        cx="50"
                        cy="50"
                        r="40"
                        className={styles.ringFill}
                        style={{
                          stroke: scoreColor(result.suitability_score),
                          strokeDasharray: `${result.suitability_score * 2.51} 251`,
                        }}
                      />
                    </svg>
                  </div>
                </div>

                {/* Summary */}
                <div className={styles.summaryCard}>
                  <h3 className={styles.cardTitle}>Summary</h3>
                  <p className={styles.summaryText}>{result.summary}</p>
                </div>

                {/* Skills grid */}
                <div className={styles.skillsGrid}>
                  <div className={styles.skillsCard}>
                    <h3 className={`${styles.cardTitle} ${styles.matched}`}>
                      ✓ Matched skills
                    </h3>
                    <div className={styles.tags}>
                      {result.matched_skills.map((s) => (
                        <span
                          key={s}
                          className={`${styles.tag} ${styles.tagSuccess}`}
                        >
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className={styles.skillsCard}>
                    <h3 className={`${styles.cardTitle} ${styles.missing}`}>
                      ✗ Missing skills
                    </h3>
                    <div className={styles.tags}>
                      {result.missing_skills.map((s) => (
                        <span
                          key={s}
                          className={`${styles.tag} ${styles.tagDanger}`}
                        >
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Skills to add */}
                <div className={styles.skillsCard}>
                  <h3 className={`${styles.cardTitle} ${styles.toAdd}`}>
                    → Skills to add
                  </h3>
                  <div className={styles.tags}>
                    {result.skills_to_add.map((s) => (
                      <span
                        key={s}
                        className={`${styles.tag} ${styles.tagAccent}`}
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
