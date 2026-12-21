CMAKE_MINIMUM_REQUIRED ( VERSION 3.24 )

# 多配置构建把可执行文件放在 vsp/<配置>/，帮助必须与可执行文件相邻。
get_property( is_multi_config GLOBAL PROPERTY GENERATOR_IS_MULTI_CONFIG )
if ( is_multi_config )
    SET( conf_suffix "$<CONFIG>/" )
else()
    SET( conf_suffix "" )
endif()
SET( vsp_help_dir "${VSP_BINARY_DIR}/vsp/${conf_suffix}help" )

INSTALL( DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/images/ DESTINATION help/images )

ADD_CUSTOM_TARGET ( copy_images ALL
        COMMAND ${CMAKE_COMMAND} -E copy_directory
        ${CMAKE_CURRENT_SOURCE_DIR}/images/
        ${vsp_help_dir}/images/

        COMMAND ${CMAKE_COMMAND} -E copy_directory
        ${CMAKE_CURRENT_SOURCE_DIR}/images/
        ${CMAKE_CURRENT_BINARY_DIR}/images/ )

INSTALL( FILES ${CMAKE_CURRENT_SOURCE_DIR}/github-pandoc.css DESTINATION help )

ADD_CUSTOM_TARGET ( copy_css ALL
        COMMAND ${CMAKE_COMMAND} -E make_directory "${vsp_help_dir}"
        COMMAND ${CMAKE_COMMAND} -E copy
        ${CMAKE_CURRENT_SOURCE_DIR}/github-pandoc.css
        ${vsp_help_dir}/github-pandoc.css )

INSTALL( FILES ${CMAKE_CURRENT_SOURCE_DIR}/vsp_help DESTINATION help )

ADD_CUSTOM_TARGET ( copy_help_marker ALL
        COMMAND ${CMAKE_COMMAND} -E make_directory "${vsp_help_dir}"
        COMMAND ${CMAKE_COMMAND} -E copy
        ${CMAKE_CURRENT_SOURCE_DIR}/vsp_help
        ${vsp_help_dir}/vsp_help )

IF( SWIG_FOUND AND PYTHONLIBS_FOUND )
    INSTALL( DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/images/ DESTINATION python/openvsp/openvsp/help_vsp/images )

    ADD_CUSTOM_TARGET ( py_mk_help_dir ALL
            COMMAND ${CMAKE_COMMAND} -E make_directory
            ${CMAKE_BINARY_DIR}/python_pseudo/openvsp/openvsp/help_vsp/ )

    ADD_CUSTOM_TARGET ( py_copy_images ALL
            COMMAND ${CMAKE_COMMAND} -E copy_directory
            ${CMAKE_CURRENT_SOURCE_DIR}/images/
            ${CMAKE_BINARY_DIR}/python_pseudo/openvsp/openvsp/help_vsp/images/ )

    ADD_DEPENDENCIES ( py_copy_images py_mk_help_dir )

    INSTALL( FILES ${CMAKE_CURRENT_SOURCE_DIR}/github-pandoc.css DESTINATION python/openvsp/openvsp/help_vsp )

    ADD_CUSTOM_TARGET ( py_copy_css ALL
            COMMAND ${CMAKE_COMMAND} -E copy
            ${CMAKE_CURRENT_SOURCE_DIR}/github-pandoc.css
            ${CMAKE_BINARY_DIR}/python_pseudo/openvsp/openvsp/help_vsp/github-pandoc.css )

    ADD_DEPENDENCIES ( py_copy_css py_mk_help_dir )

    INSTALL( FILES ${CMAKE_CURRENT_SOURCE_DIR}/vsp_help DESTINATION python/openvsp/openvsp/help_vsp )

    ADD_CUSTOM_TARGET ( py_copy_help_marker ALL
            COMMAND ${CMAKE_COMMAND} -E copy
            ${CMAKE_CURRENT_SOURCE_DIR}/vsp_help
            ${CMAKE_BINARY_DIR}/python_pseudo/openvsp/openvsp/help_vsp/vsp_help )

    ADD_DEPENDENCIES ( py_copy_help_marker py_mk_help_dir )

ENDIF( SWIG_FOUND AND PYTHONLIBS_FOUND )


# 默认使用随附的 HTML，防止本机 Pandoc 改写已校验的帮助。设为 OFF 可按上游方式重新生成。
OPTION( VSP_USE_PREGENERATED_HELP "Use bundled HTML help" ON )
IF ( NOT VSP_USE_PREGENERATED_HELP )
    INCLUDE ( pandocology )
ENDIF()

FILE ( GLOB_RECURSE HELP_FILES *.md )

FOREACH ( hpath ${HELP_FILES} )
    CMAKE_PATH ( GET hpath STEM hbase )

    # Pandoc 3.1.9 required for tex_math_gfm
    IF ( NOT VSP_USE_PREGENERATED_HELP AND EXISTS "${PANDOC_EXECUTABLE}" AND "${PANDOC_VERSION}" VERSION_GREATER_EQUAL 3.1.9 )
        ADD_DOCUMENT ( TARGET ${hbase}
                       OUTPUT_FILE ${hbase}.html
                       SOURCES ${hbase}.md
                       RESOURCE_FILES links-to-html.lua github-pandoc.css
                       PANDOC_DIRECTIVES --lua-filter=links-to-html.lua
                                         --standalone
                                         -f gfm+tex_math_gfm+yaml_metadata_block
                                         --css=github-pandoc.css
        )

        INSTALL ( FILES ${CMAKE_CURRENT_BINARY_DIR}/${hbase}.html DESTINATION help )

        ADD_CUSTOM_COMMAND ( TARGET ${hbase} POST_BUILD
                COMMAND ${CMAKE_COMMAND} -E make_directory "${vsp_help_dir}"
                COMMAND ${CMAKE_COMMAND} -E copy
                ${hbase}.html
                ${vsp_help_dir}/${hbase}.html )

        ADD_CUSTOM_COMMAND ( TARGET ${hbase} POST_BUILD
                COMMAND ${CMAKE_COMMAND} -E copy
                ${hbase}.html
                ${CMAKE_CURRENT_SOURCE_DIR}/html/${hbase}.html )

        IF( SWIG_FOUND AND PYTHONLIBS_FOUND )
            INSTALL ( FILES ${CMAKE_CURRENT_BINARY_DIR}/${hbase}.html DESTINATION python/openvsp/openvsp/help_vsp )

            ADD_CUSTOM_COMMAND ( TARGET ${hbase} POST_BUILD
                    COMMAND ${CMAKE_COMMAND} -E copy
                    ${hbase}.html
                    ${CMAKE_BINARY_DIR}/python_pseudo/openvsp/openvsp/help_vsp/${conf_suffix}${hbase}.html )
        ENDIF( SWIG_FOUND AND PYTHONLIBS_FOUND )

    ELSE()
        # Don't fail build if some HTML help files are missing.
        IF ( EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/html/${hbase}.html )
            INSTALL ( FILES ${CMAKE_CURRENT_SOURCE_DIR}/html/${hbase}.html DESTINATION help )

            ADD_CUSTOM_TARGET ( copy_html_${hbase} ALL
                    COMMAND ${CMAKE_COMMAND} -E make_directory "${vsp_help_dir}"
                    COMMAND ${CMAKE_COMMAND} -E copy
                    ${CMAKE_CURRENT_SOURCE_DIR}/html/${hbase}.html
                    ${vsp_help_dir}/${hbase}.html )

            IF( SWIG_FOUND AND PYTHONLIBS_FOUND )
                INSTALL ( FILES ${CMAKE_CURRENT_SOURCE_DIR}/html/${hbase}.html DESTINATION python/openvsp/openvsp/help_vsp )

                ADD_CUSTOM_TARGET ( py_copy_html_${hbase} ALL
                        COMMAND ${CMAKE_COMMAND} -E copy
                        ${CMAKE_CURRENT_SOURCE_DIR}/html/${hbase}.html
                        ${CMAKE_BINARY_DIR}/python_pseudo/openvsp/openvsp/help_vsp/${conf_suffix}${hbase}.html )
            ENDIF( SWIG_FOUND AND PYTHONLIBS_FOUND )

        ENDIF()
    ENDIF()

ENDFOREACH ()


