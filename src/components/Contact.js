import React, { useState } from "react";



function Contact() {
    const [success, setSuccess] = useState(false);

    const handleSubmit = (e) => {
        e.preventDefault();
        setSuccess(true);
        setTimeout(() => setSuccess(false), 4000);
    };

    return (
        <section className="contact-section">
            {/* Top Image */}
            <div className="contact-hero">
                <div className="overlay">
                    <h4 className="contact-head">Contact Us</h4>
                </div>
            </div>

            {/* Content Section */}
            <div className="container py-5">
                <div className="row align-items-start">

                    {/* Left Text */}
                    <div className="col-md-6 mb-4">
                        <p className="text-uppercase text-primary fw-bold small">Visit Us</p>
                        <h2 className="fw-bold mb-3">Get in Touch.</h2>
                        <p className="text-muted">
                            Feel free to Contact Us! We are here to help you.
                        </p>
                        <div className="col-md-6 text-center">
                            <video
                                width="600"
                                height="300"
                                autoPlay
                                loop
                                muted
                                className="img-fluid rounded"
                            >
                                <source src="/contactvd.mp4" type="video/mp4" />
                                Your browser does not support the video tag.
                            </video>
                        </div>
                    </div>

                    {/* Right Contact Cards */}
                    <div className="col-md-6">
                        <div className="p-4 shadow rounded bg-white mb-4">
                            <h5 className="fw-bold">Head Office</h5>
                            <p>Jln Cempaka Wangi No 22, Jakarta - Indonesia</p>
                            <h6 className="fw-bold mt-3">Email Us</h6>
                            <p>support@domain.tld<br />product@domain.tld</p>
                        </div>

                        <div className="p-4 shadow rounded bg-white">
                            <h5 className="fw-bold">Jakarta Branch</h5>
                            <p>Jln Cempaka Wangi No 22, Jakarta - Indonesia</p>
                            <h6 className="fw-bold mt-3">Email Us</h6>
                            <p>support@domain.tld<br />product@domain.tld</p>
                        </div>
                    </div>
                </div>

                {/* Success message example if you keep form elsewhere */}
                {success && (
                    <div className="alert alert-success mt-3">
                        ✅ Message successfully sent!
                    </div>
                )}
            </div>
        </section>
    );
}

export default Contact;
