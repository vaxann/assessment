-- Optional demo data (idempotent): the base seed ships only the admin, and a
-- student needs a class + section to exist first (FK). Adds one of each.

INSERT INTO classes(name, sections) VALUES ('One', 'A') ON CONFLICT (name) DO NOTHING;
INSERT INTO sections(name) VALUES ('A') ON CONFLICT (name) DO NOTHING;

-- Sample student (role_id = 3), reporting to the first admin.
INSERT INTO users (name, email, role_id, is_active, created_dt, reporter_id)
SELECT 'Sample Student', 'sample.student@school-admin.com', 3, true, now(),
       (SELECT id FROM users WHERE role_id = 1 ORDER BY id LIMIT 1)
WHERE NOT EXISTS (
    SELECT 1 FROM users WHERE email = 'sample.student@school-admin.com'
);

INSERT INTO user_profiles (
    user_id, gender, dob, phone, class_name, section_name, roll, admission_dt,
    father_name, father_phone, mother_name, mother_phone,
    current_address, permanent_address
)
SELECT u.id, 'Male', DATE '2011-05-09', '5551234567', 'One', 'A', 1, DATE '2020-01-15',
       'Robert Sample', '5550001111', 'Mary Sample', '5550002222',
       '123 Demo Street', '123 Demo Street'
FROM users u
WHERE u.email = 'sample.student@school-admin.com'
  AND NOT EXISTS (
      SELECT 1 FROM user_profiles p WHERE p.user_id = u.id
  );
