export default function Home() {
  return (
    <>
        <section
          id="home"
          className="hero"
        >
          <div>
            <span className="eyebrow">
              REFRIGERATION HEAT RECOVERY
            </span>

            <h1>
              Your waste heat is
              <br />
              <em>your next saving.</em>
            </h1>

            <p>
              Recover energy rejected by central refrigeration systems and put
              it to work heating your store. We handle diagnosis,
              engineering and installation, and offer third-party financing
              options.
            </p>

            <div className="hero-actions">
              <a
                className="button primary"
                href="#/simulator"
              >
                Estimate your savings →
              </a>

              <a
                className="button secondary"
                href="#/technology"
              >
                See the technology
              </a>
            </div>
          </div>

          <div className="hero-visual">
            <div>REFRIGERATION</div>

            <span className="rejected-heat">
              ↓ rejected heat
            </span>

            <div className="hero-core">
              RECUPERA
              <small>HEAT RECOVERY</small>
            </div>

            <span className="useful-energy">
              ↓ useful energy
            </span>

            <div>HOT WATER &amp; HEATING</div>
          </div>
        </section>
    </>
  );
}
