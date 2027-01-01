import { Link } from "react-router-dom";

export default function Home() {
    return (
        <main className="home-page">
            <section className="home-hero">
                <div className="hero-content">
                    <span className="eyebrow">
                        PRESERVING KNOWLEDGE · CELEBRATING HERITAGE
                    </span>

                    <h1>
                        Discover the history,
                        <span> culture and knowledge of Gojjam.</span>
                    </h1>

                    <p className="hero-description">
                        A collaborative digital encyclopedia dedicated to
                        documenting, preserving and sharing the rich heritage,
                        traditions, language and history of Gojjam.
                    </p>

                    <div className="hero-actions">
                        <a href="#about" className="button button-primary">
                            Discover Our Mission
                        </a>

                        <Link to="/register" className="button button-outline">
                            Become a Contributor
                        </Link>
                    </div>
                </div>

                <div className="hero-decoration" aria-hidden="true">
                    <div className="decoration-circle circle-one" />
                    <div className="decoration-circle circle-two" />
                    <div className="decoration-mark">ጎ</div>
                </div>
            </section>

            <section className="intro-section" id="about">
                <div className="section-heading">
                    <span className="eyebrow">ABOUT THE ENCYCLOPEDIA</span>
                    <h2>Knowledge preserved for generations</h2>
                </div>

                <p className="intro-text">
                    The Encyclopedia of Gojjam is a digital knowledge
                    initiative designed to collect, organize and preserve
                    information about the people, places, history, language,
                    culture and heritage of Gojjam. It provides a collaborative
                    platform for contributors, writers and subject specialists
                    to develop and review knowledge for future generations.
                </p>
            </section>

            <section className="features-section" id="explore">
                <div className="section-heading">
                    <span className="eyebrow">EXPLORE AND CONTRIBUTE</span>
                    <h2>A shared platform for Gojjam knowledge</h2>
                    <p>
                        Bringing together community knowledge and scholarly
                        contributions.
                    </p>
                </div>

                <div className="feature-grid">
                    <article className="feature-card">
                        <div className="feature-icon">01</div>
                        <h3>Language and Terminology</h3>
                        <p>
                            Collect and document words, expressions and
                            terminology associated with Gojjam.
                        </p>
                    </article>

                    <article className="feature-card">
                        <div className="feature-icon">02</div>
                        <h3>History and Heritage</h3>
                        <p>
                            Preserve historical accounts, cultural practices
                            and the heritage of the region.
                        </p>
                    </article>

                    <article className="feature-card">
                        <div className="feature-icon">03</div>
                        <h3>Research and Publications</h3>
                        <p>
                            Develop reviewed manuscripts and scholarly
                            contributions for the encyclopedia.
                        </p>
                    </article>
                </div>
            </section>

            <section className="contribute-section">
                <div>
                    <span className="eyebrow">JOIN THE INITIATIVE</span>
                    <h2>Help preserve the knowledge of Gojjam.</h2>
                    <p>
                        Become part of a collaborative effort to document
                        and share the region's knowledge and heritage.
                    </p>
                </div>

                <Link to="/register" className="button button-light">
                    Create an Account
                </Link>
            </section>
        </main>
    );
}