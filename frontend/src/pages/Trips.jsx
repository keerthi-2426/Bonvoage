import {
  useEffect,
  useState
} from "react";

import {
  getTrips,
  deleteTrip
} from "../api";

import {
  Link
} from "react-router-dom";


function Trips() {

  const [trips, setTrips] =
    useState([]);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");


  async function loadTrips() {

    try {

      const data =
        await getTrips();

      setTrips(data);

    } catch (err) {

      setError(
        err.message
      );

    } finally {

      setLoading(false);
    }
  }


  useEffect(() => {

    loadTrips();

  }, []);


  async function handleDelete(id) {

    if (
      !window.confirm(
        "Delete this trip?"
      )
    ) {

      return;
    }

    try {

      await deleteTrip(id);

      await loadTrips();

    } catch (err) {

      setError(
        err.message
      );
    }
  }


  return (

    <div className="page">

      <div className="page-header-row">

        <div>

          <span className="eyebrow">
            MY TRIPS
          </span>

          <h1>
            Your journeys
          </h1>

          <p>
            All your saved travel plans in one place.
          </p>

        </div>


        <Link
          to="/plan-trip"
          className="primary-button"
        >
          + New Trip
        </Link>

      </div>


      {error && (

        <div className="error-message">
          {error}
        </div>

      )}


      {loading ? (

        <div className="loading-state">
          Loading your trips...
        </div>

      ) : trips.length === 0 ? (

        <div className="empty-state">

          <div>
            ✈
          </div>

          <h3>
            No trips yet
          </h3>

          <p>
            Start planning your next adventure.
          </p>

          <Link
            to="/plan-trip"
            className="primary-button"
          >
            Plan a Trip
          </Link>

        </div>

      ) : (

        <div className="trip-grid">

          {trips.map(
            trip => (

              <div
                className="saved-trip-card"
                key={trip.id}
              >

                <div className="trip-card-top">

                  <span>
                    ✈ TRIP
                  </span>

                  <button
                    className="small-delete"
                    onClick={() =>
                      handleDelete(
                        trip.id
                      )
                    }
                  >
                    ×
                  </button>

                </div>


                <h2>
                  {trip.destination}
                </h2>

                <p className="trip-dates">
                  {trip.start_date}
                  {" → "}
                  {trip.end_date}
                </p>


                <div className="trip-meta">

                  <span>
                    👥 {trip.travelers}
                    {" traveler"}
                    {trip.travelers !== 1
                      ? "s"
                      : ""
                    }
                  </span>

                  {trip.budget && (

                    <span>
                      💰 {trip.budget}
                    </span>

                  )}

                </div>


                <div className="saved-days">

                  <strong>
                    {trip.days?.length || 0}
                  </strong>

                  <span>
                    days planned
                  </span>

                </div>

              </div>

            )
          )}

        </div>

      )}

    </div>
  );
}


export default Trips;