'use client';

interface ToastProps {
  message: string;
  visible: boolean;
}

export default function Toast({ message, visible }: ToastProps) {
  return (
    <div className={`toast${visible ? ' show' : ''}`} id="toast">
      <i className="fas fa-check-circle"></i>
      <span id="toastMsg">{message}</span>
    </div>
  );
}
