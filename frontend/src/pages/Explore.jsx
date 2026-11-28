import {
  useState
} from "react";

import {
  exploreDestination
} from "../api";


const popular = [
  "Japan",
  "France",
  "Italy",
  "India",
  "Thailand",
  "Singapore",
  "UAE",
  "Australia",
  "USA"
];


function Explore() {

  const [destination, setDestination] =
    useState("");

  const [result, setResult] =
    useState(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");


  async function search(
    selected = destination
  ) {

    if (!selected.trim()) {

      setError(
        "Enter a destination."
      );

      return;
    }

    setError("");

    setLoading(true);

    try {

      const data =
        await exploreDestination(
          selected
        );

      // Defensive defaults so a partial/unexpected API response
      // can never crash the render.
      setResult({
        destination: data.destination || selected,
        currency: data.currency || "Not available",
        best_time: data.best_time || "Not available",
        highlights: Array.isArray(data.highlights) ? data.highlights : [],
        food: Array.isArray(data.food) ? data.food : []
      });

    } catch (err) {

      console.error("Explore search failed:", err);

      setError(
        err.message || "Something went wrong."
      );

    } finally {

      setLoading(false);
    }
  }


  return (

    <div className="page">

      <div className="page-header">

        <span className="eyebrow">
          EXPLORE
        </span>

        <h1>
          Discover your destination
        </h1>

        <p>
          Search any country or destination
          and discover useful travel information.
        </p>

      </div>


      <div className="search-panel">

        <input
          value={destination}
          onChange={
            e =>
              setDestination(
                e.target.value
              )
          }
          onKeyDown={
            e => {
              if (e.key === "Enter") {
                search();
              }
            }
          }
          placeholder="Search a country or city..."
        />

        <button
          className="primary-button"
          onClick={() => search()}
        >
          {loading
            ? "Searching..."
            : "Explore"
          }
        </button>

      </div>


      {error && (

        <div className="error-message">
          {error}
        </div>

      )}


      {!result && (

        <section className="popular-section">

          <h2>
            Popular destinations
          </h2>

          <div className="destination-grid">

            {popular.map(
              item => (

                <button
                  className="destination-card"
                  key={item}
                  onClick={() => {

                    setDestination(
                      item
                    );

                    search(item);

                  }}
                >

                  <div className="destination-icon">
                    ✈
                  </div>

                  <h3>
                    {item}
                  </h3>

                  <span>
                    Explore →
                  </span>

                </button>

              )
            )}

          </div>

        </section>

      )}


      {result && (

        <section className="destination-result">

          <div className="result-hero">

            <span className="eyebrow">
              DESTINATION
            </span>

            <h2>
              {result.destination}
            </h2>

            <p>
              {result.best_time}
            </p>

          </div>


          <div className="info-grid">

            <div className="info-card">

              <span>
                CURRENCY
              </span>

              <h3>
                {result.currency}
              </h3>

            </div>


            <div className="info-card">

              <span>
                BEST TIME
              </span>

              <h3>
                {result.best_time}
              </h3>

            </div>

          </div>


          <div className="result-columns">

            <div className="content-card">

              <h3>
                Places to explore
              </h3>

              <ul>

                {result.highlights.length > 0 ? (

                  result.highlights.map(
                    (place, index) => (

                      <li key={index}>
                        {place}
                      </li>

                    )
                  )

                ) : (

                  <li>No highlights available.</li>

                )}

              </ul>

            </div>


            <div className="content-card">

              <h3>
                Food to try
              </h3>

              <ul>

                {result.food.length > 0 ? (

                  result.food.map(
                    (food, index) => (

                      <li key={index}>
                        {food}
                      </li>

                    )
                  )

                ) : (

                  <li>No recommendations available.</li>

                )}

              </ul>

            </div>

          </div>

        </section>

      )}

    </div>
  );
}


export default Explore;