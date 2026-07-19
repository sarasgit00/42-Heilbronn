/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-01 00:27:06 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-01 00:27:06 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <stdlib.h>
#include <string.h>

static void	init_usbs(t_env *env)
{
	int	i;

	i = 0;
	while (i < env->config.devs_count)
	{
		env->usb_list[i].index = i + 1;
		pthread_mutex_init(&env->usb_list[i].lock, NULL);
		pthread_cond_init(&env->usb_list[i].cond, NULL);
		env->usb_list[i].owner_index = 0;
		env->usb_list[i].cooldown_until = 0;
		env->usb_list[i].wait_line.size = 0;
		i++;
	}
}

static void	init_devs(t_env *env)
{
	int	i;

	i = 0;
	while (i < env->config.devs_count)
	{
		env->dev_list[i].index = i + 1;
		env->dev_list[i].expiry = env->config.init_time
			+ env->config.burn_limit;
		env->dev_list[i].compile_start = env->config.init_time;
		env->dev_list[i].count = 0;
		env->dev_list[i].status = STATE_INIT;
		env->dev_list[i].env = env;
		env->dev_list[i].usb_l = &env->usb_list[i];
		env->dev_list[i].usb_r = &env->usb_list[(i + 1)
			% env->config.devs_count];
		i++;
	}
}

int	setup_environment(t_env *env)
{
	env->dev_list = malloc(sizeof(t_dev) * env->config.devs_count);
	env->usb_list = malloc(sizeof(t_usb) * env->config.devs_count);
	if (!env->dev_list || !env->usb_list)
	{
		free(env->dev_list);
		free(env->usb_list);
		return (0);
	}
	pthread_mutex_init(&env->lock_state, NULL);
	pthread_mutex_init(&env->lock_print, NULL);
	pthread_cond_init(&env->cond_monitor, NULL);
	init_usbs(env);
	init_devs(env);
	return (1);
}
