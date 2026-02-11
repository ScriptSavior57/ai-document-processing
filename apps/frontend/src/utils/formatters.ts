/**
 * ID表示用のフォーマッター関数
 */

/**
 * IDを6文字+...の形式で短縮表示する
 * @param id - 元のID文字列
 * @returns 短縮されたID文字列
 */
export const truncateId = (id: string): string => {
  if (!id) return "";
  if (id.length <= 6) return id;

  return id.substring(0, 6) + "...";
};
