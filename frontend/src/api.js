async function request(
  url,
  options = {}
) {

  const response = await fetch(
    url,
    options
  );

  const data = await response.json();

  if (!response.ok) {

    throw new Error(
      data.detail ||
      data.error ||
      "Something went wrong"
    );
  }

  return data;
}


// =========================================================
// CHAT
// =========================================================

export async function sendMessage(
  question,
  sessionId = null,
  tripId = null
) {

  return request(
    "/api/chat",
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        question,
        session_id: sessionId,
        trip_id: tripId
      })
    }
  );
}


// =========================================================
// DOCUMENTS
// =========================================================

export async function uploadDocument(
  file
) {

  const formData = new FormData();

  formData.append(
    "file",
    file
  );

  return request(
    "/api/documents",
    {
      method: "POST",
      body: formData
    }
  );
}


export async function getDocuments() {

  return request(
    "/api/documents"
  );
}


export async function deleteDocument(
  id
) {

  return request(
    `/api/documents/${id}`,
    {
      method: "DELETE"
    }
  );
}


// =========================================================
// TRIPS
// =========================================================

export async function createTrip(
  trip
) {

  return request(
    "/api/trip-plan",
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify(trip)
    }
  );
}


export async function getTrips() {

  return request(
    "/api/trips"
  );
}


export async function deleteTrip(
  id
) {

  return request(
    `/api/trips/${id}`,
    {
      method: "DELETE"
    }
  );
}


// =========================================================
// EXPLORE
// =========================================================

export async function exploreDestination(
  destination
) {

  const encoded =
    encodeURIComponent(
      destination
    );

  return request(
    `/api/explore?destination=${encoded}`
  );
}


// =========================================================
// CHAT HISTORY
// =========================================================

export async function getChatHistory() {

  return request(
    "/api/chat/history"
  );
}