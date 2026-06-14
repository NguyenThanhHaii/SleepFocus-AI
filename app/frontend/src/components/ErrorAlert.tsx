type ErrorAlertProps = {
  title: string;
  message: string;
  details?: string[];
};

export function ErrorAlert({ title, message, details = [] }: ErrorAlertProps) {
  return (
    <div className="error-alert" role="alert">
      <strong>{title}</strong>
      <p>{message}</p>
      {details.length > 0 && (
        <ul>
          {details.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
