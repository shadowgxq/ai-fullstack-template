import type { AuthErrorCode } from './auth.gateway';

export const EMAIL_CODE_LENGTH = 6;
export const PASSWORD_MIN_LENGTH = 1;

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const EMAIL_CODE_PATTERN = /^\d{6}$/;

export function validateEmail(email: string): AuthErrorCode | null {
  return EMAIL_PATTERN.test(email.trim()) ? null : 'INVALID_EMAIL';
}

export function validateEmailCode(code: string): AuthErrorCode | null {
  return EMAIL_CODE_PATTERN.test(code.trim()) ? null : 'INVALID_CODE';
}

export function validatePassword(password: string): AuthErrorCode | null {
  return password.length >= PASSWORD_MIN_LENGTH && new TextEncoder().encode(password).length <= 72
    ? null
    : 'INVALID_CREDENTIALS';
}

export function validateNewPassword(password: string): AuthErrorCode | null {
  return validatePassword(password) === null ? null : 'PASSWORD_WEAK';
}

export function validatePasswordConfirmation(
  password: string,
  confirmation: string,
): AuthErrorCode | null {
  return password === confirmation ? null : 'PASSWORD_MISMATCH';
}

export function isBlankUsername(username: string): boolean {
  // 与后端 str.strip() 一致。除 Unicode 空白外还包含四个 ASCII 分隔符，保留 U+FEFF。
  return [...username].every(
    (char) => /\p{White_Space}/u.test(char) || (char >= '\u001c' && char <= '\u001f'),
  );
}

export function validateUsername(username: string): AuthErrorCode | null {
  return !isBlankUsername(username) && [...username].length <= 50 ? null : 'USERNAME_INVALID';
}
