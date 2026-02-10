export default function About() {
  return (
    <section className="about-section" id="about">
      <div className="container">
        <h2 className="results-title">About This Platform</h2>
        <div className="about-grid">
          <div className="about-card">
            <div className="about-icon">
              <i className="fas fa-robot"></i>
            </div>
            <h4>Evidence-Based Discovery</h4>
            <p>
              Extract actual pain points from real conversations with source
              citations, willingness-to-pay signals, and TAM sizing.
            </p>
          </div>
          <div className="about-card">
            <div className="about-icon">
              <i className="fas fa-chart-line"></i>
            </div>
            <h4>Market Validation Signals</h4>
            <p>
              Rough TAM calculations, willingness-to-pay indicators, and
              evidence snippets showing demand patterns.
            </p>
          </div>
          <div className="about-card">
            <div className="about-icon">
              <i className="fas fa-rocket"></i>
            </div>
            <h4>MVP Feasibility Analysis</h4>
            <p>
              Technical complexity, estimated build time, required skills, and
              go-to-market strategies.
            </p>
          </div>
        </div>
        <div className="info-box">
          <h4>
            <i className="fas fa-info-circle"></i> Proof of Concept
          </h4>
          <p>
            This is a static prototype. The actual AI-powered system requires:
          </p>
          <ul>
            <li>
              Web scraping infrastructure for LinkedIn, Reddit, Discord, Slack
            </li>
            <li>AI/LLM API integration for problem identification</li>
            <li>Data processing pipelines for cleaning and analysis</li>
            <li>Authentication and API management</li>
          </ul>
          <p>
            Currently displaying <strong>sample data</strong> to showcase
            capabilities.
          </p>
        </div>
      </div>
    </section>
  );
}
