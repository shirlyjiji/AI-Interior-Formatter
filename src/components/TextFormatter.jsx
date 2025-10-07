import React, { useState } from "react";
import axios from "axios";

function TextFormatter() {
    const dummyText = `# Chapter 1: The Discovery
It was a cold Tuesday morning when Professor Harrison made the discovery that would change everything.
## The Ancient Text
> "Where the eagle meets the sea, there lies the key to eternity."
### The Expedition Team
- Dr. Maria Rodriguez, marine archaeologist
- Professor James Chen, linguistic expert
- Captain Sarah Johnson, deep-sea diving specialist`;

    const [rawText, setRawText] = useState(dummyText);
    const [pageSize, setPageSize] = useState("6x9");
    const [fontFamily, setFontFamily] = useState("Times New Roman");
    const [exportFormat, setExportFormat] = useState("pdf");
    const [formattedData, setFormattedData] = useState(null);
    const [loading, setLoading] = useState(false);

    const baseURL = "http://localhost:7000";

    // Scaled preview dimensions in pixels
    const pageSpecs = {
        "6x9": { width: 576, height: 864, margin: 48 },
        "8.5x11": { width: 816, height: 1056, margin: 72 },
    };

    const handleFormat = async () => {
        setLoading(true);
        setFormattedData(null);
        try {
            const { data } = await axios.post(`${baseURL}/format-text`, {
                raw_text: rawText,
                page_size: pageSize,
                font_family: fontFamily,
                export_format: exportFormat,
            });
            setFormattedData(data);
        } catch (err) {
            console.error(err);
            setFormattedData({ formatted_text: "Error formatting text" });
        } finally {
            setLoading(false);
        }
    };

    const handleDownload = async (filePath) => {
        if (!filePath) return;
        const filename = filePath.split("/").pop();
        try {
            const res = await axios.get(`${baseURL}/download/${filename}`, {
                responseType: "blob",
            });
            const url = window.URL.createObjectURL(new Blob([res.data]));
            const link = document.createElement("a");
            link.href = url;
            link.setAttribute("download", filename);
            document.body.appendChild(link);
            link.click();
            link.remove();
        } catch (err) {
            console.error("Download error:", err);
        }
    };

    // Helper: Split content into pseudo-pages
    const paginateContent = (text, lineHeight = 18) => {
        const { height, margin } = pageSpecs[pageSize];
        const contentHeight = height - 2 * margin;
        const lines = text.split("\n");
        const pages = [];
        let currentPage = [];
        let accumulatedHeight = 0;

        lines.forEach((line) => {
            let lineSize = line.trim() === "" ? lineHeight / 2 : lineHeight;
            if (accumulatedHeight + lineSize > contentHeight) {
                pages.push(currentPage);
                currentPage = [];
                accumulatedHeight = 0;
            }
            currentPage.push(line);
            accumulatedHeight += lineSize;
        });

        if (currentPage.length > 0) pages.push(currentPage);

        return pages;
    };

    const renderPreviewPage = (lines, idx) => {
    let insideList = false;
    return (
        <div
            key={idx}
            style={{
                width: pageSpecs[pageSize].width,
                minHeight: pageSpecs[pageSize].height,
                margin: "1em auto",
                padding: pageSpecs[pageSize].margin,
                fontFamily: fontFamily,
                background: "white",
                border: "1px solid #ccc",
                boxShadow: "0 0 10px rgba(0,0,0,0.1)",
                boxSizing: "border-box", // important for padding to include in width
                pageBreakInside: "avoid",
            }}
        >
            <ul style={{ paddingLeft: "20px" }}>
                {lines.map((line, i) => {
                    line = line.trim();
                    if (!line) return <div key={i} style={{ margin: "0.5em 0" }} />;
                    if (line.startsWith("# ")) {
                        if (insideList) insideList = false;
                        return <h2 key={i}>{line.slice(2)}</h2>;
                    }
                    if (line.startsWith("## ")) {
                        if (insideList) insideList = false;
                        return <h3 key={i}>{line.slice(3)}</h3>;
                    }
                    if (line.startsWith("### ")) {
                        if (insideList) insideList = false;
                        return <h4 key={i}>{line.slice(4)}</h4>;
                    }
                    if (line.startsWith("- ")) {
                        insideList = true;
                        return <li key={i}>{line.slice(2)}</li>;
                    }
                    if (line.startsWith("> ")) {
                        if (insideList) insideList = false;
                        return (
                            <blockquote key={i} style={{ marginLeft: "20px", color: "grey" }}>
                                {line.slice(2)}
                            </blockquote>
                        );
                    }
                    if (insideList) insideList = false;
                    return <p key={i}>{line}</p>;
                })}
            </ul>
        </div>
    );
};

    const renderPages = (text) => {
        const pages = paginateContent(text);
        return pages.map((lines, idx) => renderPreviewPage(lines, idx));
    };

    return (
        <div className="container mt-5">
            <h2 className="text-primary fw-bold mb-3">⚡ AI Text Formatter</h2>

            <textarea
                className="form-control mb-3"
                rows={10}
                value={rawText}
                onChange={(e) => setRawText(e.target.value)}
            />

            <div className="row mb-3">
                <div className="col-md-4">
                    <label className="form-label fw-semibold">Page Size</label>
                    <select
                        className="form-select"
                        value={pageSize}
                        onChange={(e) => setPageSize(e.target.value)}
                    >
                        <option value="6x9">6x9</option>
                        <option value="8.5x11">8.5x11</option>
                    </select>
                </div>
                <div className="col-md-4">
                    <label className="form-label fw-semibold">Font Family</label>
                    <select
                        className="form-select"
                        value={fontFamily}
                        onChange={(e) => setFontFamily(e.target.value)}
                    >
                        <option value="Times New Roman">Times New Roman</option>
                        <option value="Garamond">Garamond</option>
                    </select>
                </div>
                <div className="col-md-4">
                    <label className="form-label fw-semibold">Export Format</label>
                    <select
                        className="form-select"
                        value={exportFormat}
                        onChange={(e) => setExportFormat(e.target.value)}
                    >
                        <option value="pdf">PDF</option>
                        <option value="docx">DOCX</option>
                        <option value="latex">LaTeX</option>
                    </select>
                </div>
            </div>

            <button
                className="btn btn-primary w-100 mb-4"
                onClick={handleFormat}
                disabled={loading}
            >
                {loading ? "⏳ Formatting..." : "✨ Format Text"}
            </button>

            {formattedData && (
                <div className="mb-4">
                    <h5 className="fw-bold mb-2">📄 KDP-style Multi-Page Preview:</h5>
                    {exportFormat === "pdf" && formattedData.pdf_pages && (
                        <p className="text-muted">📑 Total Pages: {formattedData.pdf_pages}</p>
                    )}
                    {renderPages(formattedData.formatted_text)}
                    <div className="d-flex gap-2 flex-wrap mt-3">
                        {formattedData.pdf_file && (
                            <button
                                className="btn btn-danger flex-fill"
                                onClick={() => handleDownload(formattedData.pdf_file)}
                            >
                                ⬇️ Download PDF
                            </button>
                        )}
                        {formattedData.docx_file && (
                            <button
                                className="btn btn-success flex-fill"
                                onClick={() => handleDownload(formattedData.docx_file)}
                            >
                                ⬇️ Download DOCX
                            </button>
                        )}
                        {formattedData.latex_file && (
                            <button
                                className="btn btn-warning flex-fill"
                                onClick={() => handleDownload(formattedData.latex_file)}
                            >
                                ⬇️ Download LaTeX
                            </button>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}

export default TextFormatter;
