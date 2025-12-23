/*
 Navicat Premium Dump SQL

 Source Server         : MySQL
 Source Server Type    : MySQL
 Source Server Version : 80043 (8.0.43)
 Source Host           : localhost:3306
 Source Schema         : caiwu

 Target Server Type    : MySQL
 Target Server Version : 80043 (8.0.43)
 File Encoding         : 65001

 Date: 22/12/2025 22:28:19
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for account_subject
-- ----------------------------
DROP TABLE IF EXISTS `account_subject`;
CREATE TABLE `account_subject`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '科目ID',
  `subject_code` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '科目编码',
  `subject_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '科目名称',
  `subject_type` tinyint NOT NULL COMMENT '科目类型：1-资产类，2-负债类，3-权益类，4-成本类，5-损益类',
  `balance_direction` tinyint NOT NULL COMMENT '余额方向：1-借方，2-贷方',
  `parent_id` int UNSIGNED NULL DEFAULT NULL COMMENT '父科目ID，NULL表示一级科目',
  `level` tinyint NOT NULL DEFAULT 1 COMMENT '科目级别：1-一级科目，2-二级科目',
  `is_enabled` tinyint NOT NULL DEFAULT 1 COMMENT '是否启用：1-启用，0-禁用',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_parent_id`(`parent_id` ASC) USING BTREE,
  INDEX `idx_subject_type`(`subject_type` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  UNIQUE INDEX `uk_subject_code_company`(`subject_code` ASC, `company_id` ASC) USING BTREE,
  CONSTRAINT `fk_account_subject_parent` FOREIGN KEY (`parent_id`) REFERENCES `account_subject` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_account_subject_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 27 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '会计科目表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of account_subject
-- ----------------------------
INSERT INTO `account_subject` VALUES (1, '1001', '库存现金', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (2, '1002', '银行存款', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (3, '1122', '应收账款', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (4, '1403', '原材料', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (5, '2202', '应付账款', 2, 2, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (6, '6001', '管理费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (7, '6401', '销售费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (8, '6601', '财务费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (9, '6001001', '差旅费', 5, 1, 6, 2, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (10, '6001002', '办公费', 5, 1, 6, 2, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `account_subject` VALUES (11, '1001', '库存现金', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (12, '1002', '银行存款', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (13, '1122', '应收账款', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (14, '1403', '原材料', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (15, '2202', '应付账款', 2, 2, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (16, '6001', '管理费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (17, '6401', '销售费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (18, '6001001', '差旅费', 5, 1, 16, 2, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (19, '6001002', '办公费', 5, 1, 16, 2, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `account_subject` VALUES (20, '1001', '库存现金', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `account_subject` VALUES (21, '1002', '银行存款', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `account_subject` VALUES (22, '1122', '应收账款', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `account_subject` VALUES (23, '1403', '原材料', 1, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `account_subject` VALUES (24, '2202', '应付账款', 2, 2, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `account_subject` VALUES (25, '6001', '管理费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `account_subject` VALUES (26, '6401', '销售费用', 5, 1, NULL, 1, 1, '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);

-- ----------------------------
-- Table structure for company_info
-- ----------------------------
DROP TABLE IF EXISTS `company_info`;
CREATE TABLE `company_info`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '企业ID',
  `company_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '企业名称',
  `admin_user_id` int UNSIGNED NULL DEFAULT NULL COMMENT '企业管理员用户ID',
  `period_type` tinyint NOT NULL DEFAULT 1 COMMENT '会计期间类型：1-自然年，2-自定义',
  `period_start_date` date NOT NULL COMMENT '会计期间开始日期',
  `period_end_date` date NOT NULL COMMENT '会计期间结束日期',
  `default_currency` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'CNY' COMMENT '默认币种',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_company`(`company_name` ASC) USING BTREE,
  INDEX `idx_admin_user_id`(`admin_user_id` ASC) USING BTREE,
  CONSTRAINT `fk_company_admin` FOREIGN KEY (`admin_user_id`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 7 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '企业信息表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of company_info
-- ----------------------------
INSERT INTO `company_info` VALUES (1, '蜀汉科技有限公司', 1, 1, '2024-01-01', '2024-12-31', 'CNY', '2025-12-22 11:53:00');
INSERT INTO `company_info` VALUES (2, '曹魏实业集团', 6, 1, '2024-01-01', '2024-12-31', 'CNY', '2025-12-22 11:53:00');
INSERT INTO `company_info` VALUES (3, '东吴贸易股份公司', 10, 1, '2024-01-01', '2024-12-31', 'CNY', '2025-12-22 11:53:00');
INSERT INTO `company_info` VALUES (6, '西晋集团', 14, 1, '2025-12-22', '2025-12-30', 'CNY', '2025-12-22 16:11:05');

-- ----------------------------
-- Table structure for customer
-- ----------------------------
DROP TABLE IF EXISTS `customer`;
CREATE TABLE `customer`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '客户ID',
  `customer_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '客户名称',
  `contact_person` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '联系人',
  `contact_phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '联系电话',
  `address` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '地址',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_customer_name`(`customer_name` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_customer_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '客户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of customer
-- ----------------------------
INSERT INTO `customer` VALUES (1, '成都商贸有限公司', '姜维', '028-99999999', '四川省成都市高新区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `customer` VALUES (2, '绵阳电子集团', '廖化', '0816-88888888', '四川省绵阳市涪城区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `customer` VALUES (3, '南充制造企业', '王平', '0817-77777777', '四川省南充市顺庆区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `customer` VALUES (4, '邢台工业集团', '张辽', '0319-66666666', '河北省邢台市桥东区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `customer` VALUES (5, '邯郸贸易公司', '张郃', '0310-55555555', '河北省邯郸市丛台区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `customer` VALUES (6, '杭州科技园', '程普', '0571-44444444', '浙江省杭州市西湖区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `customer` VALUES (7, '宁波港务集团', '黄盖', '0574-33333333', '浙江省宁波市北仑区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);

-- ----------------------------
-- Table structure for employee
-- ----------------------------
DROP TABLE IF EXISTS `employee`;
CREATE TABLE `employee`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '员工ID',
  `user_id` int UNSIGNED NULL DEFAULT NULL COMMENT '关联用户ID',
  `employee_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '员工姓名',
  `department` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '部门',
  `position` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '职位',
  `contact_phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '联系电话',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_employee_name`(`employee_name` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  INDEX `fk_employee_user`(`user_id` ASC) USING BTREE,
  CONSTRAINT `fk_employee_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_employee_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 14 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '员工表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of employee
-- ----------------------------
INSERT INTO `employee` VALUES (1, 2, '关羽', '财务部', '财务总监', '13800000002', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 1);
INSERT INTO `employee` VALUES (2, 3, '张飞', '销售部', '销售经理', '13800000003', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 1);
INSERT INTO `employee` VALUES (3, 5, '赵云', '市场部', '市场专员', '13800000005', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 1);
INSERT INTO `employee` VALUES (4, NULL, '黄忠', '采购部', '采购主管', '13800000014', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `employee` VALUES (5, NULL, '魏延', '技术部', '技术经理', '13800000015', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `employee` VALUES (6, 8, '许褚', '财务部', '财务经理', '13800000008', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 2);
INSERT INTO `employee` VALUES (7, 9, '典韦', '行政部', '行政主管', '13800000009', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 2);
INSERT INTO `employee` VALUES (8, NULL, '夏侯惇', '销售部', '销售总监', '13800000016', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `employee` VALUES (9, NULL, '夏侯渊', '市场部', '市场总监', '13800000017', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `employee` VALUES (10, 12, '吕蒙', '财务部', '财务总监', '13800000012', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 3);
INSERT INTO `employee` VALUES (11, 13, '陆逊', '战略部', '战略规划师', '13800000013', '2025-12-22 11:53:00', '2025-12-22 21:50:20', 3);
INSERT INTO `employee` VALUES (12, NULL, '太史慈', '采购部', '采购经理', '13800000018', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `employee` VALUES (13, NULL, '甘宁', '销售部', '销售主管', '13800000019', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);

-- ----------------------------
-- Table structure for expense
-- ----------------------------
DROP TABLE IF EXISTS `expense`;
CREATE TABLE `expense`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '费用ID',
  `employee_id` int UNSIGNED NOT NULL COMMENT '员工ID',
  `expense_type_id` int UNSIGNED NOT NULL COMMENT '费用类型ID',
  `expense_amount` decimal(18, 2) NOT NULL COMMENT '费用金额',
  `expense_date` date NOT NULL COMMENT '费用日期',
  `voucher_id` int UNSIGNED NULL DEFAULT NULL COMMENT '关联凭证ID',
  `created_by` int UNSIGNED NULL DEFAULT NULL COMMENT '创建人ID',
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '备注',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_employee_id`(`employee_id` ASC) USING BTREE,
  INDEX `idx_expense_type_id`(`expense_type_id` ASC) USING BTREE,
  INDEX `idx_expense_date`(`expense_date` ASC) USING BTREE,
  INDEX `idx_voucher_id`(`voucher_id` ASC) USING BTREE,
  INDEX `idx_created_by`(`created_by` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_expense_created_by` FOREIGN KEY (`created_by`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_expense_employee` FOREIGN KEY (`employee_id`) REFERENCES `employee` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_expense_type` FOREIGN KEY (`expense_type_id`) REFERENCES `expense_type` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_expense_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `voucher` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_expense_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '费用报销表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of expense
-- ----------------------------
INSERT INTO `expense` VALUES (1, 2, 4, 2000.00, '2025-12-23', 1, 3, '出差北京', '2025-12-22 20:17:34', '2025-12-22 20:45:59', 1);
INSERT INTO `expense` VALUES (2, 2, 4, 1010.00, '2025-12-21', NULL, 3, '交通费', '2025-12-22 20:49:04', '2025-12-22 20:49:04', 1);

-- ----------------------------
-- Table structure for expense_type
-- ----------------------------
DROP TABLE IF EXISTS `expense_type`;
CREATE TABLE `expense_type`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '费用类型ID',
  `expense_type_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '费用类型名称',
  `subject_id` int UNSIGNED NOT NULL COMMENT '关联会计科目ID',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_subject_id`(`subject_id` ASC) USING BTREE,
  UNIQUE INDEX `uk_expense_type_name_company`(`expense_type_name` ASC, `company_id` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_expense_type_subject` FOREIGN KEY (`subject_id`) REFERENCES `account_subject` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_expense_type_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '费用类型表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of expense_type
-- ----------------------------
INSERT INTO `expense_type` VALUES (4, '差旅费', 9, '2025-12-22 19:01:19', '2025-12-22 19:01:19', 1);

-- ----------------------------
-- Table structure for operation_log
-- ----------------------------
DROP TABLE IF EXISTS `operation_log`;
CREATE TABLE `operation_log`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志ID',
  `user_id` int UNSIGNED NULL DEFAULT NULL COMMENT '用户ID',
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '用户名',
  `operation_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '操作类型（如：登录、新增凭证、修改科目等）',
  `operation_module` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '操作模块',
  `operation_desc` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '操作描述',
  `request_method` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '请求方法（GET、POST等）',
  `request_url` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '请求URL',
  `request_params` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '请求参数',
  `ip_address` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT 'IP地址',
  `status` tinyint NOT NULL DEFAULT 1 COMMENT '操作状态：1-成功，0-失败',
  `error_message` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '错误信息',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE,
  INDEX `idx_operation_type`(`operation_type` ASC) USING BTREE,
  INDEX `idx_created_at`(`created_at` ASC) USING BTREE,
  CONSTRAINT `fk_operation_log_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '操作日志表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of operation_log
-- ----------------------------

-- ----------------------------
-- Table structure for permission
-- ----------------------------
DROP TABLE IF EXISTS `permission`;
CREATE TABLE `permission`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '权限ID',
  `permission_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '权限名称',
  `permission_code` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '权限编码（如：voucher:create）',
  `permission_type` tinyint NOT NULL COMMENT '权限类型：1-菜单，2-按钮，3-接口',
  `parent_id` int UNSIGNED NULL DEFAULT NULL COMMENT '父权限ID',
  `sort_order` int UNSIGNED NOT NULL DEFAULT 0 COMMENT '排序序号',
  `description` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '权限描述',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_permission_code`(`permission_code` ASC) USING BTREE,
  INDEX `idx_parent_id`(`parent_id` ASC) USING BTREE,
  CONSTRAINT `fk_permission_parent` FOREIGN KEY (`parent_id`) REFERENCES `permission` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 45 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '权限表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of permission
-- ----------------------------
INSERT INTO `permission` VALUES (1, '查看会计科目', 'account_subject:view', 0, NULL, 0, '查看会计科目列表和详情', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (2, '创建会计科目', 'account_subject:create', 0, NULL, 0, '创建新的会计科目', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (3, '修改会计科目', 'account_subject:update', 0, NULL, 0, '修改已有的会计科目', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (4, '删除会计科目', 'account_subject:delete', 0, NULL, 0, '删除会计科目', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (5, '查看凭证', 'voucher:view', 0, NULL, 0, '查看凭证列表和详情', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (6, '创建凭证', 'voucher:create', 0, NULL, 0, '创建新凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (7, '修改凭证', 'voucher:update', 0, NULL, 0, '修改凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (8, '删除凭证', 'voucher:delete', 0, NULL, 0, '删除凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (9, '查看采购单', 'purchase:view', 0, NULL, 0, '查看采购单列表和详情', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (10, '创建采购单', 'purchase:create', 0, NULL, 0, '创建新采购单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (11, '修改采购单', 'purchase:update', 0, NULL, 0, '修改采购单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (12, '删除采购单', 'purchase:delete', 0, NULL, 0, '删除采购单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (13, '为采购单生成凭证', 'purchase:create_voucher', 0, NULL, 0, '为采购单生成付款凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (14, '查看销售单', 'sale:view', 0, NULL, 0, '查看销售单列表和详情', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (15, '创建销售单', 'sale:create', 0, NULL, 0, '创建新销售单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (16, '修改销售单', 'sale:update', 0, NULL, 0, '修改销售单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (17, '删除销售单', 'sale:delete', 0, NULL, 0, '删除销售单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (18, '为销售单生成凭证', 'sale:create_voucher', 0, NULL, 0, '为销售单生成收款凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (19, '查看费用报销', 'expense:view', 0, NULL, 0, '查看费用报销列表和详情', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (20, '创建费用报销', 'expense:create', 0, NULL, 0, '创建新费用报销单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (21, '修改费用报销', 'expense:update', 0, NULL, 0, '修改费用报销单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (22, '删除费用报销', 'expense:delete', 0, NULL, 0, '删除费用报销单', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (23, '为费用报销生成凭证', 'expense:create_voucher', 0, NULL, 0, '为费用报销生成凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (24, '查看供应商', 'supplier:view', 0, NULL, 0, '查看供应商列表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (25, '创建供应商', 'supplier:create', 0, NULL, 0, '创建供应商', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (26, '修改供应商', 'supplier:update', 0, NULL, 0, '修改供应商', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (27, '删除供应商', 'supplier:delete', 0, NULL, 0, '删除供应商', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (28, '查看客户', 'customer:view', 0, NULL, 0, '查看客户列表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (29, '创建客户', 'customer:create', 0, NULL, 0, '创建客户', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (30, '修改客户', 'customer:update', 0, NULL, 0, '修改客户', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (31, '删除客户', 'customer:delete', 0, NULL, 0, '删除客户', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (32, '查看员工', 'employee:view', 0, NULL, 0, '查看员工列表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (33, '创建员工', 'employee:create', 0, NULL, 0, '创建员工', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (34, '修改员工', 'employee:update', 0, NULL, 0, '修改员工', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (35, '删除员工', 'employee:delete', 0, NULL, 0, '删除员工', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (36, '查看税务信息', 'tax:view', 0, NULL, 0, '查看税种和计提列表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (37, '创建税务信息', 'tax:create', 0, NULL, 0, '创建税种和计提', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (38, '修改税务信息', 'tax:update', 0, NULL, 0, '修改税种和计提', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (39, '删除税务信息', 'tax:delete', 0, NULL, 0, '删除税种和计提', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (40, '为税务计提生成凭证', 'tax:create_voucher', 0, NULL, 0, '为税务计提生成凭证', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (41, '查看仪表盘', 'dashboard:view', 0, NULL, 0, '查看仪表盘统计数据', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (42, '查看利润表', 'report:view:profit_loss', 0, NULL, 0, '查看利润表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (43, '查看资产负债表', 'report:view:balance_sheet', 0, NULL, 0, '查看资产负债表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');
INSERT INTO `permission` VALUES (44, '查看现金流量表', 'report:view:cash_flow', 0, NULL, 0, '查看现金流量表', '2025-12-22 16:58:34', '2025-12-22 16:58:34');

-- ----------------------------
-- Table structure for purchase
-- ----------------------------
DROP TABLE IF EXISTS `purchase`;
CREATE TABLE `purchase`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '采购ID',
  `supplier_id` int UNSIGNED NOT NULL COMMENT '供应商ID',
  `purchase_date` date NOT NULL COMMENT '采购日期',
  `purchase_amount` decimal(18, 2) NOT NULL COMMENT '采购金额',
  `payable_subject_id` int UNSIGNED NOT NULL COMMENT '应付账款科目ID',
  `voucher_id` int UNSIGNED NULL DEFAULT NULL COMMENT '关联凭证ID',
  `created_by` int UNSIGNED NULL DEFAULT NULL COMMENT '创建人ID',
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '备注',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_supplier_id`(`supplier_id` ASC) USING BTREE,
  INDEX `idx_purchase_date`(`purchase_date` ASC) USING BTREE,
  INDEX `idx_payable_subject_id`(`payable_subject_id` ASC) USING BTREE,
  INDEX `idx_voucher_id`(`voucher_id` ASC) USING BTREE,
  INDEX `idx_created_by`(`created_by` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_purchase_created_by` FOREIGN KEY (`created_by`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_purchase_subject` FOREIGN KEY (`payable_subject_id`) REFERENCES `account_subject` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_purchase_supplier` FOREIGN KEY (`supplier_id`) REFERENCES `supplier` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_purchase_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `voucher` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_purchase_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 10 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '采购表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of purchase
-- ----------------------------

-- ----------------------------
-- Table structure for role
-- ----------------------------
DROP TABLE IF EXISTS `role`;
CREATE TABLE `role`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '角色ID',
  `role_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '角色名称',
  `role_code` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '角色编码',
  `description` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '角色描述',
  `status` tinyint NOT NULL DEFAULT 1 COMMENT '状态：1-启用，0-禁用',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_role_code`(`role_code` ASC) USING BTREE,
  INDEX `idx_status`(`status` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 4 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '角色表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of role
-- ----------------------------
INSERT INTO `role` VALUES (1, '企业管理员', 'company_admin', '拥有企业的所有权限', 1, '2025-12-22 11:49:03', '2025-12-22 11:49:03');
INSERT INTO `role` VALUES (2, '财务人员', 'finance_staff', '具有财务操作权限', 1, '2025-12-22 11:49:03', '2025-12-22 11:49:03');
INSERT INTO `role` VALUES (3, '普通员工', 'employee', '基本查看和报销权限', 1, '2025-12-22 11:49:03', '2025-12-22 11:49:03');

-- ----------------------------
-- Table structure for role_permission
-- ----------------------------
DROP TABLE IF EXISTS `role_permission`;
CREATE TABLE `role_permission`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '关联ID',
  `role_id` int UNSIGNED NOT NULL COMMENT '角色ID',
  `permission_id` int UNSIGNED NOT NULL COMMENT '权限ID',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_role_permission`(`role_id` ASC, `permission_id` ASC) USING BTREE,
  INDEX `idx_role_id`(`role_id` ASC) USING BTREE,
  INDEX `idx_permission_id`(`permission_id` ASC) USING BTREE,
  CONSTRAINT `fk_role_permission_permission` FOREIGN KEY (`permission_id`) REFERENCES `permission` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `fk_role_permission_role` FOREIGN KEY (`role_id`) REFERENCES `role` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 67 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '角色权限关联表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of role_permission
-- ----------------------------
INSERT INTO `role_permission` VALUES (1, 2, 2, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (2, 2, 4, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (3, 2, 3, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (4, 2, 1, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (5, 2, 29, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (6, 2, 31, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (7, 2, 30, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (8, 2, 28, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (9, 2, 41, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (10, 2, 33, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (11, 2, 35, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (12, 2, 34, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (13, 2, 32, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (14, 2, 20, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (15, 2, 23, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (16, 2, 22, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (17, 2, 21, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (18, 2, 19, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (19, 2, 10, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (20, 2, 13, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (21, 2, 12, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (22, 2, 11, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (23, 2, 9, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (24, 2, 43, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (25, 2, 44, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (26, 2, 42, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (27, 2, 15, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (28, 2, 18, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (29, 2, 17, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (30, 2, 16, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (31, 2, 14, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (32, 2, 25, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (33, 2, 27, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (34, 2, 26, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (35, 2, 24, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (36, 2, 37, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (37, 2, 40, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (38, 2, 39, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (39, 2, 38, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (40, 2, 36, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (41, 2, 6, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (42, 2, 8, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (43, 2, 7, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (44, 2, 5, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (64, 3, 41, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (65, 3, 20, '2025-12-22 16:58:34');
INSERT INTO `role_permission` VALUES (66, 3, 19, '2025-12-22 16:58:34');

-- ----------------------------
-- Table structure for sale
-- ----------------------------
DROP TABLE IF EXISTS `sale`;
CREATE TABLE `sale`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '销售ID',
  `customer_id` int UNSIGNED NOT NULL COMMENT '客户ID',
  `sale_date` date NOT NULL COMMENT '销售日期',
  `sale_amount` decimal(18, 2) NOT NULL COMMENT '销售金额',
  `receivable_subject_id` int UNSIGNED NOT NULL COMMENT '应收账款科目ID',
  `voucher_id` int UNSIGNED NULL DEFAULT NULL COMMENT '关联凭证ID',
  `created_by` int UNSIGNED NULL DEFAULT NULL COMMENT '创建人ID',
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '备注',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_customer_id`(`customer_id` ASC) USING BTREE,
  INDEX `idx_sale_date`(`sale_date` ASC) USING BTREE,
  INDEX `idx_receivable_subject_id`(`receivable_subject_id` ASC) USING BTREE,
  INDEX `idx_voucher_id`(`voucher_id` ASC) USING BTREE,
  INDEX `idx_created_by`(`created_by` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_sale_created_by` FOREIGN KEY (`created_by`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_sale_customer` FOREIGN KEY (`customer_id`) REFERENCES `customer` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_sale_subject` FOREIGN KEY (`receivable_subject_id`) REFERENCES `account_subject` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_sale_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `voucher` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_sale_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 10 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '销售表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of sale
-- ----------------------------

-- ----------------------------
-- Table structure for supplier
-- ----------------------------
DROP TABLE IF EXISTS `supplier`;
CREATE TABLE `supplier`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '供应商ID',
  `supplier_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '供应商名称',
  `contact_person` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '联系人',
  `contact_phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '联系电话',
  `address` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '地址',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_supplier_name`(`supplier_name` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_supplier_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '供应商表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of supplier
-- ----------------------------
INSERT INTO `supplier` VALUES (1, '成都原材料供应商', '黄忠', '028-88888888', '四川省成都市武侯区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `supplier` VALUES (2, '重庆设备制造厂', '魏延', '023-66666666', '重庆市渝北区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `supplier` VALUES (3, '西安物流公司', '马超', '029-77777777', '陕西省西安市雁塔区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 1);
INSERT INTO `supplier` VALUES (4, '许昌钢铁集团', '夏侯惇', '0374-55555555', '河南省许昌市魏都区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `supplier` VALUES (5, '洛阳机械厂', '夏侯渊', '0379-44444444', '河南省洛阳市涧西区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 2);
INSERT INTO `supplier` VALUES (6, '建业电子科技', '太史慈', '025-33333333', '江苏省南京市建邺区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);
INSERT INTO `supplier` VALUES (7, '苏州纺织公司', '甘宁', '0512-22222222', '江苏省苏州市工业园区', '2025-12-22 11:53:00', '2025-12-22 11:53:00', 3);

-- ----------------------------
-- Table structure for system_config
-- ----------------------------
DROP TABLE IF EXISTS `system_config`;
CREATE TABLE `system_config`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '参数ID',
  `config_key` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '参数键',
  `config_value` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '参数值',
  `config_desc` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '参数描述',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_config_key`(`config_key` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '系统参数表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of system_config
-- ----------------------------

-- ----------------------------
-- Table structure for tax_accrual
-- ----------------------------
DROP TABLE IF EXISTS `tax_accrual`;
CREATE TABLE `tax_accrual`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '计提ID',
  `tax_type_id` int UNSIGNED NOT NULL COMMENT '税种ID',
  `accrual_date` date NOT NULL COMMENT '计提日期',
  `tax_base` decimal(18, 2) NOT NULL COMMENT '计税基数',
  `tax_amount` decimal(18, 2) NOT NULL COMMENT '税额',
  `voucher_id` int UNSIGNED NULL DEFAULT NULL COMMENT '关联凭证ID',
  `created_by` int UNSIGNED NULL DEFAULT NULL COMMENT '创建人ID',
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '备注',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_tax_type_id`(`tax_type_id` ASC) USING BTREE,
  INDEX `idx_accrual_date`(`accrual_date` ASC) USING BTREE,
  INDEX `idx_voucher_id`(`voucher_id` ASC) USING BTREE,
  INDEX `idx_created_by`(`created_by` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_tax_accrual_created_by` FOREIGN KEY (`created_by`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_tax_accrual_tax_type` FOREIGN KEY (`tax_type_id`) REFERENCES `tax_type` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_tax_accrual_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `voucher` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_tax_accrual_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 9 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '税金计提表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tax_accrual
-- ----------------------------

-- ----------------------------
-- Table structure for tax_type
-- ----------------------------
DROP TABLE IF EXISTS `tax_type`;
CREATE TABLE `tax_type`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '税种ID',
  `tax_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '税种名称',
  `tax_rate` decimal(5, 4) NOT NULL COMMENT '税率（小数形式，如0.13表示13%）',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_tax_name_company`(`tax_name` ASC, `company_id` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_tax_type_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '税种表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tax_type
-- ----------------------------

-- ----------------------------
-- Table structure for user
-- ----------------------------
DROP TABLE IF EXISTS `user`;
CREATE TABLE `user`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户名',
  `password` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '密码（加密存储）',
  `real_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '真实姓名',
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '邮箱',
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '手机号',
  `company_id` int UNSIGNED NULL DEFAULT NULL COMMENT '所属企业ID',
  `is_admin` tinyint NOT NULL DEFAULT 0 COMMENT '是否企业管理员：1-是，0-否',
  `status` tinyint NOT NULL DEFAULT 1 COMMENT '状态：1-启用，0-禁用',
  `last_login_at` datetime NULL DEFAULT NULL COMMENT '最后登录时间',
  `last_login_ip` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '最后登录IP',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_username`(`username` ASC) USING BTREE,
  INDEX `idx_status`(`status` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 15 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '用户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of user
-- ----------------------------
INSERT INTO `user` VALUES (1, 'liubei', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '刘备', 'liubei@shuhan.com', '13800000001', 1, 1, 1, '2025-12-22 21:31:51', '127.0.0.1', '2025-12-22 11:53:00', '2025-12-22 21:31:50');
INSERT INTO `user` VALUES (2, 'guanyu', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '关羽', 'guanyu@shuhan.com', '13800000002', 1, 0, 1, '2025-12-22 18:36:24', '127.0.0.1', '2025-12-22 11:53:00', '2025-12-22 18:36:23');
INSERT INTO `user` VALUES (3, 'zhangfei', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '张飞', 'zhangfei@shuhan.com', '13800000003', 1, 0, 1, '2025-12-22 21:25:30', '127.0.0.1', '2025-12-22 11:53:00', '2025-12-22 21:25:30');
INSERT INTO `user` VALUES (4, 'zhugeliang', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '诸葛亮', 'zhugeliang@shuhan.com', '13800000004', 1, 1, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (5, 'zhaoyun', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '赵云', 'zhaoyun@shuhan.com', '13800000005', 1, 0, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (6, 'caocao', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '曹操', 'caocao@caowei.com', '13800000006', 2, 1, 1, '2025-12-22 21:15:23', '127.0.0.1', '2025-12-22 11:53:00', '2025-12-22 21:15:22');
INSERT INTO `user` VALUES (7, 'simayii', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '司马懿', 'simayii@caowei.com', '13800000007', 2, 1, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (8, 'xuchu', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '许褚', 'xuchu@caowei.com', '13800000008', 2, 0, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (9, 'dianwei', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '典韦', 'dianwei@caowei.com', '13800000009', 2, 0, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (10, 'sunquan', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '孙权', 'sunquan@dongwu.com', '13800000010', 3, 1, 1, '2025-12-22 15:30:39', '127.0.0.1', '2025-12-22 11:53:00', '2025-12-22 15:30:38');
INSERT INTO `user` VALUES (11, 'zhouyu', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '周瑜', 'zhouyu@dongwu.com', '13800000011', 3, 1, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (12, 'lvmeng', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '吕蒙', 'lvmeng@dongwu.com', '13800000012', 3, 0, 1, NULL, NULL, '2025-12-22 11:53:00', '2025-12-22 15:23:27');
INSERT INTO `user` VALUES (13, 'luxun', 'scrypt:32768:8:1$dQGmuYoxsaLCZv1u$281501b4ba5a2f21efa7b990ca220030fa9ee7bd4c5e13aba7bed9ca11cf47c209a7abecba1a636a2e86c7e2e63bb2ee0f320238cd5baa725ee50be622aa129c', '陆逊', 'luxun@dongwu.com', '13800000013', 3, 0, 1, '2025-12-22 15:41:31', '127.0.0.1', '2025-12-22 11:53:00', '2025-12-22 15:41:30');
INSERT INTO `user` VALUES (14, 'simazhao', 'scrypt:32768:8:1$f0CvCuyO9B2FHHaO$d7e665f7ba5bc17605c37483442749bf3d65b4dd531b4cc6723d4a57da0536b144c6c334906b166c6fdd7262ac0ae60b2dd09bc676c1322b78583dd90e0270e9', '司马昭', NULL, NULL, 6, 1, 1, '2025-12-22 18:07:24', '127.0.0.1', '2025-12-22 16:02:53', '2025-12-22 18:07:23');

-- ----------------------------
-- Table structure for user_role
-- ----------------------------
DROP TABLE IF EXISTS `user_role`;
CREATE TABLE `user_role`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '关联ID',
  `user_id` int UNSIGNED NOT NULL COMMENT '用户ID',
  `role_id` int UNSIGNED NOT NULL COMMENT '角色ID',
  `company_id` int UNSIGNED NOT NULL COMMENT '企业ID',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_user_role_company`(`user_id` ASC, `role_id` ASC, `company_id` ASC) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE,
  INDEX `idx_role_id`(`role_id` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_user_role_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `fk_user_role_role` FOREIGN KEY (`role_id`) REFERENCES `role` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `fk_user_role_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 16 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '用户角色关联表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of user_role
-- ----------------------------
INSERT INTO `user_role` VALUES (1, 1, 1, 1, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (2, 4, 1, 1, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (3, 2, 2, 1, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (4, 3, 3, 1, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (5, 5, 3, 1, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (6, 6, 1, 2, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (7, 7, 1, 2, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (8, 8, 2, 2, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (9, 9, 3, 2, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (10, 10, 1, 3, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (11, 11, 1, 3, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (12, 12, 2, 3, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (13, 13, 3, 3, '2025-12-22 11:53:00');
INSERT INTO `user_role` VALUES (15, 14, 1, 6, '2025-12-22 16:11:05');

-- ----------------------------
-- Table structure for voucher
-- ----------------------------
DROP TABLE IF EXISTS `voucher`;
CREATE TABLE `voucher`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '凭证ID',
  `voucher_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '凭证编号',
  `voucher_date` date NOT NULL COMMENT '凭证日期',
  `summary` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '凭证摘要',
  `created_by` int UNSIGNED NULL DEFAULT NULL COMMENT '创建人ID',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1 COMMENT '所属企业ID',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_voucher_date`(`voucher_date` ASC) USING BTREE,
  INDEX `idx_created_by`(`created_by` ASC) USING BTREE,
  UNIQUE INDEX `uk_voucher_no_company`(`voucher_no` ASC, `company_id` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_voucher_created_by` FOREIGN KEY (`created_by`) REFERENCES `user` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `fk_voucher_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '凭证表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of voucher
-- ----------------------------
INSERT INTO `voucher` VALUES (1, 'PZ202512220001', '2025-12-22', '员工张飞费用报销', 1, '2025-12-22 20:45:59', '2025-12-22 20:45:59', 1);

-- ----------------------------
-- Table structure for voucher_entry
-- ----------------------------
DROP TABLE IF EXISTS `voucher_entry`;
CREATE TABLE `voucher_entry`  (
  `id` int UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '分录ID',
  `voucher_id` int UNSIGNED NOT NULL COMMENT '凭证ID',
  `subject_id` int UNSIGNED NOT NULL COMMENT '会计科目ID',
  `debit_amount` decimal(18, 2) NOT NULL DEFAULT 0.00 COMMENT '借方金额',
  `credit_amount` decimal(18, 2) NOT NULL DEFAULT 0.00 COMMENT '贷方金额',
  `summary` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '分录摘要',
  `sort_order` int UNSIGNED NOT NULL DEFAULT 0 COMMENT '排序序号',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `company_id` int UNSIGNED NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_voucher_id`(`voucher_id` ASC) USING BTREE,
  INDEX `idx_subject_id`(`subject_id` ASC) USING BTREE,
  INDEX `idx_company_id`(`company_id` ASC) USING BTREE,
  CONSTRAINT `fk_voucher_entry_company` FOREIGN KEY (`company_id`) REFERENCES `company_info` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_voucher_entry_subject` FOREIGN KEY (`subject_id`) REFERENCES `account_subject` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_voucher_entry_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `voucher` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '凭证分录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of voucher_entry
-- ----------------------------
INSERT INTO `voucher_entry` VALUES (1, 1, 9, 2000.00, 0.00, '张飞费用报销', 0, '2025-12-22 20:45:59', 1);
INSERT INTO `voucher_entry` VALUES (2, 1, 2, 0.00, 2000.00, '张飞费用报销', 1, '2025-12-22 20:45:59', 1);

-- ----------------------------
-- View structure for v_user_company
-- ----------------------------
DROP VIEW IF EXISTS `v_user_company`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_user_company` AS select `u`.`id` AS `user_id`,`u`.`username` AS `username`,`u`.`real_name` AS `real_name`,`u`.`email` AS `email`,`u`.`phone` AS `phone`,`u`.`is_admin` AS `is_admin`,`u`.`status` AS `status`,`u`.`company_id` AS `company_id`,`c`.`company_name` AS `company_name`,`c`.`period_type` AS `period_type`,`c`.`period_start_date` AS `period_start_date`,`c`.`period_end_date` AS `period_end_date`,`c`.`default_currency` AS `default_currency`,group_concat(distinct `r`.`role_name` order by `r`.`role_name` ASC separator ', ') AS `role_names`,group_concat(distinct `r`.`role_code` order by `r`.`role_code` ASC separator ', ') AS `role_codes`,`u`.`created_at` AS `created_at` from (((`user` `u` left join `company_info` `c` on((`u`.`company_id` = `c`.`id`))) left join `user_role` `ur` on(((`u`.`id` = `ur`.`user_id`) and (`u`.`company_id` = `ur`.`company_id`)))) left join `role` `r` on((`ur`.`role_id` = `r`.`id`))) group by `u`.`id`,`u`.`username`,`u`.`real_name`,`u`.`email`,`u`.`phone`,`u`.`is_admin`,`u`.`status`,`u`.`company_id`,`c`.`company_name`,`c`.`period_type`,`c`.`period_start_date`,`c`.`period_end_date`,`c`.`default_currency`,`u`.`created_at`;

SET FOREIGN_KEY_CHECKS = 1;
