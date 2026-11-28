import {
  NavLink
} from "react-router-dom";


function Sidebar() {

  const links = [
    {
      path: "/",
      label: "Home",
      icon: "⌂"
    },

    {
      path: "/plan-trip",
      label: "Plan a Trip",
      icon: "✈"
    },

    {
      path: "/explore",
      label: "Explore",
      icon: "◉"
    },

    {
      path: "/documents",
      label: "Documents",
      icon: "▤"
    },

    {
      path: "/trips",
      label: "My Trips",
      icon: "▣"
    },

    {
      path: "/chat",
      label: "AI Chat",
      icon: "✦"
    }
  ];


  return (

    <aside className="sidebar">

      <div className="brand">

        <div className="brand-logo">
          B
        </div>

        <div>

          <h2>
            Bonvoyage
          </h2>

          <span>
            AI Travel Assistant
          </span>

        </div>

      </div>


      <nav className="navigation">

        {links.map(
          link => (

            <NavLink
              key={link.path}
              to={link.path}
              end={link.path === "/"}
              className={
                ({ isActive }) =>
                  isActive
                    ? "nav-link active"
                    : "nav-link"
              }
            >

              <span className="nav-icon">
                {link.icon}
              </span>

              <span>
                {link.label}
              </span>

            </NavLink>

          )
        )}

      </nav>


      <div className="sidebar-footer">

        <span>
          ✦
        </span>

        <p>
          Plan smarter.
          <br />
          Travel better.
        </p>

      </div>

    </aside>
  );
}


export default Sidebar;