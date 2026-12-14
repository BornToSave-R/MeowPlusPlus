import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from meowc import parse, MeowFailure

class ParserTests(unittest.TestCase):
    def test_accepts_basic_program(self):
        parse('小猫整数 main() 喵 返回 0 嗷 呜')
    def test_accepts_if_else(self):
        parse('小猫整数 main() 喵 小猫整数 x 变成 1 嗷 如果 (x 大于 0) 喵 返回 1 嗷 呜 否则 喵 返回 0 嗷 呜 呜')
    def test_missing_semicolon_has_specific_error(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 小猫整数 x 变成 3 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1007')
    def test_missing_semicolon_before_next_statement(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 小猫整数 age 变成 3 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1007')
    def test_initializer_list_has_clear_error(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 数组[] 变成 喵 1, 2, 3呜 嗷')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1008')
    def test_missing_semicolon_between_declarations(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 a 变成 1 小猫整数 b 变成 2 嗷')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1007')
    def test_unclosed_block_has_specific_error(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 返回 0 嗷')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1003')
    def test_expression_ast_respects_precedence(self):
        root=parse('小猫整数 main() 喵 小猫整数 result 变成 1 加 2 乘 3 嗷 返回 result 嗷 呜')
        function=root.children[0]
        declaration=function.children[0]
        expr=declaration.children[0]
        self.assertEqual(expr.kind,'Binary')
        self.assertEqual(expr.value,'+')
        self.assertEqual(expr.children[1].kind,'Binary')
        self.assertEqual(expr.children[1].value,'*')

    def test_undeclared_variable_is_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 返回 missing 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code,'E2001')

    def test_initializer_type_mismatch_is_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 小猫整数 count 变成 "猫" 嗷 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code,'E2002')

    def test_assignment_type_mismatch_is_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 小猫整数 count 变成 1 嗷 count 变成 "猫" 嗷 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code,'E2002')

    def test_nested_block_has_its_own_scope(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 喵 小猫整数 secret 变成 7 嗷 呜 返回 secret 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code,'E2001')

    def test_function_parameters_enter_scope(self):
        parse('小猫整数 add(小猫整数 left, 小猫整数 right) 喵 返回 left 加 right 嗷 呜')

    def test_condition_is_parsed_and_checked(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 如果 (missing 大于 0) 返回 0 嗷 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code,'E2001')

    def test_unmatched_parenthesis(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main( 喵 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1006')

    def test_declaration_without_initializer_registers_symbol(self):
        parse('小猫整数 main() 喵 小猫整数 x 嗷 返回 x 嗷 呜')

    def test_declaration_without_initializer_then_assign(self):
        parse('小猫整数 main() 喵 小猫整数 x 嗷 x 变成 1 嗷 返回 x 嗷 呜')

    def test_class_method_can_see_field(self):
        parse('声明猫猫类喵 A 喵 小猫整数 v 嗷 小猫整数 取() 喵 返回 v 嗷 呜 呜 嗷')

    def test_class_field_does_not_leak_to_outer_scope(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('声明猫猫类喵 A 喵 小猫整数 v 变成 0 嗷 呜 嗷 小猫整数 main() 喵 返回 v 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2001')

    def test_for_loop_variable_enters_body_scope(self):
        parse('小猫整数 main() 喵 巡逻喵 (小猫整数 i 变成 0 嗷 i 小于 3 嗷 i 长一岁喵) 喵 返回 i 嗷 呜 返回 0 嗷 呜')

    def test_for_loop_variable_does_not_escape(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 巡逻喵 (小猫整数 i 变成 0 嗷 i 小于 3 嗷 i 长一岁喵) 喵 返回 0 嗷 呜 返回 i 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2001')

    def test_bool_from_int_is_allowed(self):
        parse('小猫整数 main() 喵 小猫布尔 b 变成 1 嗷 返回 0 嗷 呜')

    def test_compound_assignment_parses(self):
        parse('小猫整数 main() 喵 小猫整数 x 变成 1 嗷 x 加变成 2 嗷 返回 x 嗷 呜')

    def test_template_and_qualified_type_declarations(self):
        parse('小猫整数 main() 喵 小猫向量<小猫整数> values 嗷 小猫字典<小猫字符串, 小猫整数> counts 嗷 返回 0 嗷 呜')

    def test_nested_template_declaration(self):
        parse('小猫整数 main() 喵 小猫向量<小猫向量<小猫整数>> values 嗷 返回 0 嗷 呜')

    def test_const_static_and_constexpr_declarations(self):
        parse('小猫整数 main() 喵 小猫不可变 小猫整数 fixed 变成 3 嗷 小猫静止 小猫整数 count 变成 0 嗷 返回 fixed 加 count 嗷 呜')
        parse('小猫编译期常量 小猫整数 answer 变成 42 嗷')

    def test_template_statement_missing_terminator_is_detected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 小猫向量<小猫整数> values 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1007')

    def test_namespace_member_does_not_leak(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫命名空间喵 n 喵 小猫整数 g 变成 1 嗷 呜 小猫整数 main() 喵 返回 g 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2001')

    def test_namespace_qualified_member_is_visible(self):
        parse('小猫命名空间喵 n 喵 小猫整数 g 变成 1 嗷 呜 小猫整数 main() 喵 返回 n 猫猫的 g 嗷 呜')

    def test_raw_semicolon_is_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 返回 0; 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1010')

    def test_raw_curly_braces_are_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() { 返回 0 嗷 }')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1009')


    def test_qualified_namespace_assignment_is_not_a_declaration(self):
        parse('小猫命名空间喵 n 喵 小猫整数 g 变成 1 嗷 呜 小猫整数 main() 喵 n::g 变成 5 嗷 n 猫猫的 g 加变成 1 嗷 返回 n::g 嗷 呜')

    def test_qualified_namespace_assignment_type_mismatch(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫命名空间喵 n 喵 小猫整数 g 变成 1 嗷 呜 小猫整数 main() 喵 小猫字符串 s 变成 n::g 嗷 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2002')

    def test_unconsumed_expression_tokens_are_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 main() 喵 1 2 嗷 返回 0 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E1001')

    def test_shift_expression_parses(self):
        parse('小猫整数 half() 喵 返回 8 吃进 1 嗷 呜')

    def test_anonymous_namespace_members_are_visible_in_translation_unit(self):
        parse('小猫命名空间喵 喵 小猫整数 g 变成 1 嗷 呜 小猫整数 main() 喵 返回 g 嗷 呜')

    def test_function_call_argument_count_is_checked(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 add(小猫整数 a, 小猫整数 b) 喵 返回 a 加 b 嗷 呜 小猫整数 main() 喵 返回 add(1) 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2003')

    def test_function_call_argument_types_are_checked(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 add(小猫整数 a, 小猫整数 b) 喵 返回 a 加 b 嗷 呜 小猫整数 main() 喵 返回 add(1, "x") 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2004')

    def test_function_return_type_is_checked(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 wrong() 喵 返回 "x" 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2005')

    def test_return_outside_function_is_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('返回 0 嗷')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2006')

    def test_function_missing_return_value_is_rejected(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫整数 wrong() 喵 返回 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2005')

    def test_void_function_cannot_return_a_value(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫空 wrong() 喵 返回 1 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2005')

    def test_namespace_function_can_call_sibling_unqualified(self):
        parse('小猫命名空间喵 n 喵 小猫整数 base(小猫整数 x) 喵 返回 x 加 1 嗷 呜 小猫整数 next(小猫整数 x) 喵 返回 base(x) 嗷 呜 呜 小猫整数 main() 喵 返回 n::next(2) 嗷 呜')

    def test_namespace_function_signature_is_checked(self):
        with self.assertRaises(MeowFailure) as ctx:
            parse('小猫命名空间喵 n 喵 小猫整数 f(小猫整数 x) 喵 返回 x 嗷 呜 呜 小猫整数 main() 喵 返回 n::f("x") 嗷 呜')
        self.assertEqual(ctx.exception.diagnostic.code, 'E2004')

    def test_function_defined_later_is_registered_before_analysis(self):
        parse('小猫整数 main() 喵 返回 add(2, 3) 嗷 呜 小猫整数 add(小猫整数 a, 小猫整数 b) 喵 返回 a 加 b 嗷 呜')

    def test_overloaded_function_signatures_select_compatible_candidate(self):
        parse('小猫整数 pick(小猫整数 x) 喵 返回 x 嗷 呜 小猫字符串 pick(小猫字符串 x) 喵 返回 x 嗷 呜 小猫整数 main() 喵 返回 pick(3) 嗷 呜')

    def test_template_function_is_left_to_cpp_backend(self):
        parse('猫猫模板喵 <猫猫类型名 T> T identity(T value) 喵 返回 value 嗷 呜 小猫整数 main() 喵 返回 identity(3) 嗷 呜')

    def test_function_name_can_be_used_as_a_value(self):
        parse('小猫整数 f() 喵 返回 1 嗷 呜 小猫整数 main() 喵 小猫自适应类型 callback 变成 f 嗷 返回 callback() 嗷 呜')

    def test_overload_prefers_exact_parameter_type(self):
        parse('小猫字符串 pick(小猫长整数 x) 喵 返回 "long" 嗷 呜 小猫整数 pick(小猫整数 x) 喵 返回 x 嗷 呜 小猫整数 main() 喵 返回 pick(3) 嗷 呜')

    def test_preprocessor_only_source_is_accepted(self):
        parse('#include <iostream>')

    def test_valid_function_signature_and_call(self):
        parse('小猫整数 add(小猫整数 a, 小猫整数 b) 喵 返回 a 加 b 嗷 呜 小猫整数 main() 喵 返回 add(1, 2) 嗷 呜')

if __name__ == '__main__': unittest.main()
