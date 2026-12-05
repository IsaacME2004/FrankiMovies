CREATE DATABASE IF NOT EXISTS frankimovies CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

USE frankimovies;

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    correo VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    nivel VARCHAR(20) NOT NULL DEFAULT 'usuario',
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE peliculas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    sinopsis TEXT,
    genero VARCHAR(30) NOT NULL,
    precio_renta INT NOT NULL,
    precio_compra INT NOT NULL,
    cantidad INT NOT NULL DEFAULT 5,
    poster VARCHAR(500),
    trailer VARCHAR(500),
    duracion INT,
    anio INT
);

CREATE TABLE rentas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    pelicula_id INT NOT NULL,
    tipo VARCHAR(10) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(20) NOT NULL DEFAULT 'activo',
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
    FOREIGN KEY (pelicula_id) REFERENCES peliculas(id)
);

INSERT INTO
    peliculas (
        titulo,
        sinopsis,
        genero,
        precio_renta,
        precio_compra,
        cantidad,
        poster,
        trailer,
        duracion,
        anio
    )
VALUES
    (
        'John Wick 4',
        'John Wick enfrenta a una organización mundial que puso precio a su cabeza, en una pelea que lo lleva por varias ciudades del mundo.',
        'accion',
        59,
        149,
        5,
        '',
        '',
        169,
        2023
    ),
    (
        'Top Gun: Maverick',
        'Maverick vuelve a entrenar a un grupo de pilotos jóvenes para una misión casi imposible, entre ellos el hijo de su amigo Goose.',
        'accion',
        59,
        149,
        5,
        '',
        '',
        130,
        2022
    ),
    (
        'Mad Max: Furia en el camino',
        'En un desierto sin agua ni gasolina, Max se une a Furiosa para escapar de un tirano que controla todo.',
        'accion',
        49,
        129,
        5,
        '',
        '',
        120,
        2015
    ),
    (
        'Spider-Man: Sin camino a casa',
        'Un hechizo sale mal y Peter Parker debe enfrentar villanos de otros universos mientras todos olvidan quién es.',
        'accion',
        59,
        149,
        5,
        '',
        '',
        148,
        2021
    ),
    (
        '¿Qué pasó ayer?',
        'Cuatro amigos despiertan en Las Vegas sin recordar nada de la noche anterior y con el novio perdido antes de su boda.',
        'comedia',
        39,
        99,
        5,
        '',
        '',
        100,
        2009
    ),
    (
        'Shrek',
        'Un ogro gruñón hace un trato para rescatar a una princesa y recuperar su pantano, con un burro que no se calla nunca.',
        'comedia',
        39,
        99,
        5,
        '',
        '',
        90,
        2001
    ),
    (
        'Ted',
        'Un oso de peluche que cobró vida de niño sigue viviendo con su dueño adulto, entre fiestas, pleitos y problemas de pareja.',
        'comedia',
        39,
        99,
        5,
        '',
        '',
        106,
        2012
    ),
    (
        'Jumanji: En la selva',
        'Cuatro jóvenes quedan atrapados dentro de un videojuego y deben terminarlo para salir, cada uno en el cuerpo de otro personaje.',
        'comedia',
        49,
        129,
        5,
        '',
        '',
        119,
        2017
    ),
    (
        'El Conjuro',
        'Dos investigadores de fenómenos paranormales ayudan a una familia aterrorizada por una presencia oscura en su casa.',
        'terror',
        49,
        129,
        5,
        '',
        '',
        112,
        2013
    ),
    (
        'Eso',
        'Un grupo de niños se enfrenta a un payaso malvado que aparece cada 27 años en su pueblo para alimentarse del miedo.',
        'terror',
        49,
        129,
        5,
        '',
        '',
        135,
        2017
    ),
    (
        
        'Un lugar en silencio',
        'Una familia sobrevive en silencio total porque unas criaturas cazan guiadas por el sonido.',
        'terror',
        49,
        129,
        5,
        '',
        '',
        90,
        2018
    ),
    (
        'Sonríe',
        'Una doctora empieza a ver personas sonriendo de forma extraña antes de morir, y descubre una maldición que pasa de persona en persona.',
        'terror',
        49,
        129,
        5,
        '',
        '',
        115,
        2022
    );

