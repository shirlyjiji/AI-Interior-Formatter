import React from "react";
import { Link } from "react-router-dom";


function Header() {
    return (
        <header className="site-header d-flex justify-content-between align-items-center px-4 shadow-sm">
            {/* Logo on the left */}
            <Link to="/" className="navbar-brand fw-bold">
                <img src="/DOCi.png" alt="AI Interior Formatter" className="logo" />
            </Link>

            {/* Centered nav links */}
            <nav className="navbar-links d-flex gap-4 mx-auto">
                <Link to="/" className="nav-links ">Home</Link>
                <Link to="/InteriorFormatter" className="nav-links">Formatter</Link>
                <Link to="/contact" className="nav-links">Contact</Link>
            </nav>

            {/* Button on the right */}
            <div className="button-div">
                <Link to="/generate" className="btn header-btn">
                    AI Interior Formatter
                </Link>
            </div>
        </header>



    );
}

export default Header;
