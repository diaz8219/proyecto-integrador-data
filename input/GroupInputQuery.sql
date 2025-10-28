SELECT 
    g.id AS grupo_id,
    g.nombre AS nombre_grupo,
    g.semestre,
    m.nombre AS nombre_materia,
    COUNT(DISTINCT e.id) AS total_estudiantes,
    COUNT(a.id) AS total_asistencias,
    SUM(CASE WHEN a.estado = 'PRESENTE' THEN 1 ELSE 0 END) AS total_presentes,
    SUM(CASE WHEN a.estado = 'AUSENTE' THEN 1 ELSE 0 END) AS total_ausentes,
    ROUND(
        (SUM(CASE WHEN a.estado = 'PRESENTE' THEN 1 ELSE 0 END) / 
        NULLIF(COUNT(a.id), 0)) * 100, 2
    ) AS porcentaje_asistencia
FROM grupos AS g
LEFT JOIN materias AS m 
    ON g.fk_materia = m.id
LEFT JOIN estudiantes AS e 
    ON g.id = e.fk_grupo
LEFT JOIN asistencias AS a 
    ON g.id = a.fk_grupo
GROUP BY 
    g.id, g.nombre, g.semestre, m.nombre
ORDER BY 
    porcentaje_asistencia DESC;