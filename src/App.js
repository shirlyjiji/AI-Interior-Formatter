import logo from './logo.svg';
import React, { useState, useEffect } from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import './App.css';
import AutoGenFormatter from './components/TextFormatter';
import Header from './components/Header';
import Home from './components/Home';
import Contact from './components/Contact';
function App() {
  return (
    <Router>
      <Header />
      <main className="p-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/InteriorFormatter" element={<AutoGenFormatter />} />
          <Route path="/contact" element={<Contact />} />
        </Routes>
      </main>
    </Router>
  );
}

export default App;
