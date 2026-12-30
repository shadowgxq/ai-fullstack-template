/** 只在判空时忽略空白，长度校验和登录请求保留用户名原文。 */
export function validateCredentials(
  username: string,
  password: string,
): { username?: string; password?: string } {
  const errors: { username?: string; password?: string } = {};
  // 与后端 str.strip() 一致。除 Unicode 空白外还包含四个 ASCII 分隔符，保留 U+FEFF。
  const chars = Array.from(username);
  const blank = chars.every(
    (char) => /\p{White_Space}/u.test(char) || (char >= '\u001c' && char <= '\u001f'),
  );
  if (blank) errors.username = '用户名不能为空';
  else if (chars.length > 50) errors.username = '用户名最多 50 个字符';
  // 使用 Unicode code point 计算 UTF-8 字节数，不依赖宿主 TextEncoder。
  let bytes = 0;
  let invalidUnicode = false;
  for (const char of password) {
    const code = char.codePointAt(0)!;
    if (code >= 0xd800 && code <= 0xdfff) invalidUnicode = true;
    bytes += code <= 0x7f ? 1 : code <= 0x7ff ? 2 : code <= 0xffff ? 3 : 4;
  }
  if (!password || bytes > 72 || invalidUnicode)
    errors.password = '密码不能为空，且 UTF-8 长度不能超过 72 字节';
  return errors;
}
