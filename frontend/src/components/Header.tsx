interface HeaderProps {
  onReset: () => void;
  disabled: boolean;
}

export default function Header({ onReset, disabled }: HeaderProps) {
  return (
    <header className="header">
      <div className="header-left">
        <span className="logo">&#9835;</span>
        <h1>SpotifyQL</h1>
      </div>
      <button className="reset-btn" onClick={onReset} disabled={disabled}>
        Reset
      </button>
    </header>
  );
}
