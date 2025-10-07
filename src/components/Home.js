import React from "react";
import { Link } from "react-router-dom";


export default function Home() {
    return (
        <div className="home-page">
            {/* Hero Section */}
            <header className="hero-section">
                <div className="container text-center">
                    <h1 className="hero-title">AI Interior Formatter</h1>
                    <p className="hero-subtitle">
                        Transform your raw text into professional, KDP-compliant interiors in seconds.
                    </p>
                    <Link to="/interiorformatter" className="btn btn-started btn-lg mt-3">
                        Get Started
                    </Link>
                </div>
            </header>

            {/* Features Section */}
            <section className="features-section py-5">
                <div className="container">
                    <h2 className="text-center mb-5 feature">Features</h2>
                    <div className="row text-center">
                        <div className="col-md-4 mb-4">
                            <div className="feature-card p-4">
                                <h5 className="auto-format">Auto Formatting</h5>
                                <p>Headings, page numbers, margins, and fonts adjusted automatically.</p>
                            </div>
                        </div>
                        <div className="col-md-4 mb-4">
                            <div className="feature-card p-4">
                                <h5 className="auto-format">Multiple Page Sizes</h5>
                                <p>Export PDF in 6x9, 8.5x11, and other popular dimensions.</p>
                            </div>
                        </div>
                        <div className="col-md-4 mb-4">
                            <div className="feature-card p-4">
                                <h5 className="auto-format">KDP-Compliant</h5>
                                <p>Includes proper bleeds, trims, and formatting for print-ready output.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Call to Action */}
            <section className="cta-section py-5">
                <div className="container">
                    <div className="row align-items-center">

                        {/* Left column: Text + Button */}
                        <div className="col-md-6 
                        text-center text-md-start mb-4 mb-md-0 cta-section1">
                            <h3>Ready to format your manuscript?</h3>
                            <Link to="/interiorformatter" className="btn btn-primary btn-lg mt-3">
                                Start Formatting
                            </Link>
                        </div>

                        {/* Right column: Video */}
                        <div className="col-md-6 text-center">
                            <video
                                width="320"
                                height="240"
                                autoPlay
                                loop
                                muted
                                className="img-fluid rounded"
                            >
                                <source src="/bgvideo.mp4" type="video/mp4" />
                                Your browser does not support the video tag.
                            </video>
                        </div>

                    </div>
                </div>
            </section>
        </div>
    );
}
