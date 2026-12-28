#!/bin/sh
# Runs a WordPress on this machine only, with PHP and SQLite, and the tests against it:
#
#     sh tests/wordpress.sh        (in the folder of the package; it needs php, curl and unzip)
set -eu
D=$(mktemp -d); P=${PORT:-8932}; trap 'pkill -P $S 2>/dev/null; kill $S 2>/dev/null; rm -rf "$D"' EXIT; S=
curl -sSfL -o "$D/wp.zip" https://wordpress.org/latest.zip
curl -sSfL -o "$D/sq.zip" https://downloads.wordpress.org/plugin/sqlite-database-integration.latest-stable.zip
unzip -q "$D/wp.zip" -d "$D"; W="$D/wordpress"; unzip -q "$D/sq.zip" -d "$W/wp-content/plugins"
Q="$W/wp-content/plugins/sqlite-database-integration"
sed "s#{SQLITE_IMPLEMENTATION_FOLDER_PATH}#$Q#; s#{SQLITE_PLUGIN}#sqlite-database-integration/load.php#" "$Q/db.copy" > "$W/wp-content/db.php"
cat > "$W/wp-config.php" <<X
<?php
foreach (['DB_NAME' => 'wp', 'DB_USER' => '', 'DB_PASSWORD' => '', 'DB_HOST' => '', 'DB_CHARSET' => 'utf8mb4', 'DB_COLLATE' => '', 'DISABLE_WP_CRON' => true, 'WP_HTTP_BLOCK_EXTERNAL' => true, 'AUTOMATIC_UPDATER_DISABLED' => true, 'WP_ENVIRONMENT_TYPE' => 'local', 'WP_HOME' => 'http://127.0.0.1:$P', 'WP_SITEURL' => 'http://127.0.0.1:$P'] as \$k => \$v) define(\$k, \$v);
foreach (['AUTH_KEY', 'SECURE_AUTH_KEY', 'LOGGED_IN_KEY', 'NONCE_KEY', 'AUTH_SALT', 'SECURE_AUTH_SALT', 'LOGGED_IN_SALT', 'NONCE_SALT'] as \$k) define(\$k, 'only for a test ' . \$k);
\$table_prefix = 'wp_';
if (!defined('ABSPATH')) define('ABSPATH', __DIR__ . '/');
require_once ABSPATH . 'wp-settings.php';
X
mkdir -p "$W/wp-content/mu-plugins"
cat > "$W/wp-content/mu-plugins/test.php" <<'X'
<?php
add_filter('pre_wp_mail', '__return_true');
add_action('init', function () {
    register_post_type('book', ['public' => true, 'label' => 'Books', 'show_in_rest' => true, 'rest_base' => 'books', 'supports' => ['title', 'editor', 'custom-fields']]);
    register_post_meta('book', 'pages', ['type' => 'integer', 'single' => true, 'show_in_rest' => true]);
    register_post_meta('post', 'origin', ['type' => 'string', 'single' => true, 'show_in_rest' => true]);
});
X
cat > "$D/install.php" <<'X'
<?php
if ($argv[2] === 'install') define('WP_INSTALLING', true);
$_SERVER['HTTP_HOST'] = '127.0.0.1'; $_SERVER['REQUEST_METHOD'] = 'GET'; $_SERVER['SERVER_PROTOCOL'] = 'HTTP/1.1';
require $argv[1] . '/wp-load.php';
if ($argv[2] === 'install') {
    require ABSPATH . 'wp-admin/includes/upgrade.php';
    wp_install('Test', 'admin', 'admin@example.com', true, '', bin2hex(random_bytes(12)));
    update_option('permalink_structure', '/%postname%/');
} else {
    flush_rewrite_rules();
    echo WP_Application_Passwords::create_new_application_password(1, ['name' => 'tests'])[0];
}
X
php "$D/install.php" "$W" install
WORDPRESS_PASSWORD=$(php "$D/install.php" "$W" password)
WORDPRESS_URL=http://127.0.0.1:$P WORDPRESS_USER=admin
export WORDPRESS_PASSWORD WORDPRESS_URL WORDPRESS_USER
PHP_CLI_SERVER_WORKERS=4 php -S 127.0.0.1:$P -t "$W" "$W/index.php" >/dev/null 2>&1 & S=$!
for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null "$WORDPRESS_URL/wp-json/" && break; sleep 1; done
"${SURAES:-suraes}" test
