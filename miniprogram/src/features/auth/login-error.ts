import { ApiError, errorMessage } from '../../shared/api/errors';

export function loginErrorMessage(error: unknown): string {
  if (error instanceof ApiError && error.kind === 'http') {
    if (error.status === 401 && error.code === 40101) return '用户名或密码错误';
    if (error.status === 429 && error.code === 42901) return '登录失败次数过多，请稍后再试';
  }
  return errorMessage(error);
}
