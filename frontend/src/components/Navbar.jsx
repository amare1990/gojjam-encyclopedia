import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav>
      <Link to="/">Home</Link>
      {" | "}
      <Link to="/dashboard">Dashboard</Link>
      {" | "}
      <Link to="/keywords">Keywords</Link>
      {" | "}
      <Link to="/manuscripts">Manuscripts</Link>
    </nav>
  );
}

export default Navbar;
