module.exports = {
  root: true,
  env: {
    node: true,
    browser: true,
    es2022: true,
  },
  extends: [
    "plugin:vue/vue3-essential",
    "eslint:recommended",
  ],
  parserOptions: {
    ecmaVersion: "latest",
    sourceType: "module",
  },
  rules: {
    "no-console": process.env.NODE_ENV === "production" ? "warn" : "off",
    "no-debugger": process.env.NODE_ENV === "production" ? "warn" : "off",
    "vue/multi-word-component-names": "off",
    // 放宽变量使用规则
    "no-unused-vars": "off",
    "@typescript-eslint/no-unused-vars": "off",
    "prefer-const": "off",
    // 放宽Vue组件规则
    "vue/no-unused-vars": "off",
    "vue/no-unused-components": "off",
    "vue/require-default-prop": "off",
    "vue/require-prop-types": "off",
    // 允许空的catch块
    "no-empty": "off",
    // 关闭undefined变量检查（TypeScript会处理）
    "no-undef": "off",
    // 允许使用any类型
    "@typescript-eslint/no-explicit-any": "off",
    "@typescript-eslint/no-any": "off",
    // 关闭一些格式化相关规则
    "no-trailing-spaces": "off",
    "eol-last": "off",
    "comma-dangle": "off",
    "semi": "off",
    "quotes": "off",
    // 允许使用require
    "@typescript-eslint/no-var-requires": "off",
    // 允许空函数
    "@typescript-eslint/no-empty-function": "off",
    "no-empty-function": "off",
    // 彻底关闭prettier相关规则
    "prettier/prettier": "off",
    // 关闭更多格式化规则
    "indent": "off",
    "space-before-function-paren": "off",
    "space-in-parens": "off",
    "object-curly-spacing": "off",
    "array-bracket-spacing": "off",
    "computed-property-spacing": "off",
    "key-spacing": "off",
    "keyword-spacing": "off",
    "no-multiple-empty-lines": "off",
    "padded-blocks": "off",
    "space-before-blocks": "off",
    "space-infix-ops": "off",
    "spaced-comment": "off",
  },
};
