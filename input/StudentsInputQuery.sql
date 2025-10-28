SELECT
    e.id AS estudiante_id,
    e.genero,
    e.programa,
    e.semestre AS semestre_estudiante,
    e.fecha_nacimiento,
    a.id AS asistencia_id,
    a.estado,
    a.fecha AS fecha_asistencia,
    a.observaciones,
    a.fk_grupo AS grupo_id
FROM estudiantes AS e
INNER JOIN asistencias AS a
    ON e.id = a.fk_estudiante
ORDER BY e.id, a.fecha;