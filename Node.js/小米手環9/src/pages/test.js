import {defineComponent} from "ux-types"

export default defineComponent({
  // 頁面級組件的數據模型，影響傳入數據的覆蓋機制：private內定義的屬性不允許被覆蓋
  private: {
    title: "示例頁面"
  }
})
