import {
  Link
} from "react-router-dom";


function Home() {

  return (

    <div className="page">

      <section className="hero">

        <div className="hero-content">

          <span className="eyebrow">
            ✦ YOUR AI TRAVEL COMPANION
          </span>

          <h1>
            Your next adventure
            <br />
            starts here.
          </h1>

          <p>
            Explore destinations, create personalized
            itineraries and ask questions about your
            travel documents with Bonvoyage.
          </p>


          <div className="hero-actions">

            <Link
              to="/plan-trip"
              className="primary-button"
            >
              Plan My Trip →
            </Link>

            <Link
              to="/explore"
              className="secondary-button"
            >
              Explore Destinations
            </Link>

          </div>

        </div>


        <div className="hero-visual">

          <div className="globe-card">

            <div className="globe">
              ✈
            </div>

            <span>
              ANYWHERE IN THE WORLD
            </span>

          </div>

        </div>

      </section>


      <section className="feature-section">

        <div className="section-heading">

          <span>
            WHAT BONVOYAGE CAN DO
          </span>

          <h2>
            Everything you need for your journey.
          </h2>

        </div>


        <div className="feature-grid">

          <Link
            to="/plan-trip"
            className="feature-card"
          >

            <div className="feature-icon">
              ✈
            </div>

            <h3>
              Plan a Trip
            </h3>

            <p>
              Create a personalized itinerary
              based on your destination, dates,
              budget and interests.
            </p>

          </Link>


          <Link
            to="/explore"
            className="feature-card"
          >

            <div className="feature-icon">
              ◉
            </div>

            <h3>
              Explore
            </h3>

            <p>
              Discover places, food, currency
              and useful travel information for
              destinations around the world.
            </p>

          </Link>


          <Link
            to="/documents"
            className="feature-card"
          >

            <div className="feature-icon">
              ▤
            </div>

            <h3>
              Travel Documents
            </h3>

            <p>
              Upload your tickets and bookings,
              then ask questions about your
              personal travel information.
            </p>

          </Link>


          <Link
            to="/chat"
            className="feature-card"
          >

            <div className="feature-icon">
              ✦
            </div>

            <h3>
              AI Travel Chat
            </h3>

            <p>
              Ask general questions or get answers
              directly from your uploaded documents.
            </p>

          </Link>

        </div>

      </section>

    </div>
  );
}


export default Home;