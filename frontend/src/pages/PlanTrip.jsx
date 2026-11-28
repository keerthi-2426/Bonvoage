import {
  useState
} from "react";

import {
  createTrip
} from "../api";


function PlanTrip() {

  const [form, setForm] = useState({

    destination: "",
    start_date: "",
    end_date: "",
    travelers: 1,
    budget: "",
    interests: ""

  });


  const [trip, setTrip] = useState(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");


  function handleChange(e) {

    const {
      name,
      value
    } = e.target;

    setForm(
      previous => ({
        ...previous,
        [name]: value
      })
    );
  }


  async function handleSubmit(e) {

    e.preventDefault();

    setError("");

    setTrip(null);

    if (!form.destination.trim()) {

      setError(
        "Please enter a destination."
      );

      return;
    }

    if (!form.start_date || !form.end_date) {

      setError(
        "Please select your travel dates."
      );

      return;
    }


    setLoading(true);

    try {

      const result =
        await createTrip({
          ...form,
          travelers: Number(
            form.travelers
          )
        });

      setTrip(result);

    } catch (err) {

      setError(
        err.message
      );

    } finally {

      setLoading(false);
    }
  }


  return (

    <div className="page">

      <div className="page-header">

        <div>

          <span className="eyebrow">
            TRIP PLANNER
          </span>

          <h1>
            Plan your trip
          </h1>

          <p>
            Tell us about your journey and
            Bonvoyage will create an itinerary.
          </p>

        </div>

      </div>


      <div className="planner-layout">

        <form
          className="form-card"
          onSubmit={handleSubmit}
        >

          <div className="form-group">

            <label>
              Destination
            </label>

            <input
              name="destination"
              value={form.destination}
              onChange={handleChange}
              placeholder="e.g. Paris, Japan, Bali..."
            />

          </div>


          <div className="form-row">

            <div className="form-group">

              <label>
                Start date
              </label>

              <input
                type="date"
                name="start_date"
                value={form.start_date}
                onChange={handleChange}
              />

            </div>


            <div className="form-group">

              <label>
                End date
              </label>

              <input
                type="date"
                name="end_date"
                value={form.end_date}
                onChange={handleChange}
              />

            </div>

          </div>


          <div className="form-row">

            <div className="form-group">

              <label>
                Travelers
              </label>

              <input
                type="number"
                min="1"
                name="travelers"
                value={form.travelers}
                onChange={handleChange}
              />

            </div>


            <div className="form-group">

              <label>
                Budget
              </label>

              <input
                name="budget"
                value={form.budget}
                onChange={handleChange}
                placeholder="e.g. ₹1,00,000"
              />

            </div>

          </div>


          <div className="form-group">

            <label>
              Interests
            </label>

            <input
              name="interests"
              value={form.interests}
              onChange={handleChange}
              placeholder="Food, history, beaches, shopping"
            />

          </div>


          {error && (

            <div className="error-message">
              {error}
            </div>

          )}


          <button
            className="primary-button full-width"
            disabled={loading}
          >

            {loading
              ? "Creating itinerary..."
              : "Create My Itinerary →"
            }

          </button>

        </form>


        <div className="trip-preview">

          {!trip && (

            <div className="empty-preview">

              <div className="large-icon">
                ✈
              </div>

              <h2>
                Your itinerary will appear here
              </h2>

              <p>
                Fill in your trip details and
                we'll organize your journey.
              </p>

            </div>

          )}


          {trip && (

            <div className="itinerary-card">

              <div className="itinerary-header">

                <span>
                  YOUR TRIP
                </span>

                <h2>
                  {trip.destination}
                </h2>

                <p>
                  {trip.start_date}
                  {" → "}
                  {trip.end_date}
                </p>

              </div>


              {trip.days.map(
                day => (

                  <div
                    className="day-card"
                    key={day.day}
                  >

                    <div className="day-number">
                      {day.day}
                    </div>

                    <div>

                      <h3>
                        {day.title}
                      </h3>

                      <ul>

                        {day.activities.map(
                          (activity, index) => (

                            <li key={index}>
                              {activity}
                            </li>

                          )
                        )}

                      </ul>

                    </div>

                  </div>

                )
              )}

            </div>

          )}

        </div>

      </div>

    </div>
  );
}


export default PlanTrip;